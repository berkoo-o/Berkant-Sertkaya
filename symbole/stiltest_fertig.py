# Stiltests fertig machen: Bilder + Titel/Untertitel + Stimme, Geräusche und Musik. Aufruf: python stiltest_fertig.py <Bilderordner-Wurzel> <Zielordner> [S1 S2 S3]
import sys, os, glob, subprocess, json, math
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); ROOT, OUT = sys.argv[1], sys.argv[2]; SEL = sys.argv[3:] or ['S1', 'S2', 'S3']; SR = 48000; FPS = 25; os.makedirs(OUT, exist_ok=True)
W = [w for w in json.load(open(f'{D}/voice/words_take2.json', encoding='utf-8'))['words'] if not w['text'].startswith('[')]
F = lambda f, s: ImageFont.truetype(f'{D}/blender/font_{f}.ttf', s)
def dec(p, a=0., d=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).copy()
def sfx(k): g = [p for p in glob.glob(f'{D}/sfx/*.wav') if k in p]; assert g, k; return g[0]
rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12)); db = lambda v: 10 ** (v / 20)
def put(m, x, t, g=1., fi=.004, fo=.08):
    x = x.copy(); n, k = int(fi * SR), min(len(x), int(fo * SR)); x[:n] *= np.linspace(0, 1, n); x[-k:] *= np.linspace(1, 0, k); i = int(t * SR); x = x[:max(0, len(m) - i)]; m[i:i + len(x)] += x * g
def peak(x, at=.5): return x / (np.abs(x).max() + 1e-9) * at
# Ausschnitt der Stimme, Untertitelzeilen (Beginn im Clip, Text), Geräusche
H = [('Dieses kleine E heißt:', 0.), ('In deiner Packung darf weniger\ndrin sein, als draufsteht.', 1.92)]
C = {'S1': dict(v=(0., 5.08), sub=H), 'S3': dict(v=(0., 5.08), sub=H), 'S2': dict(v=(39.26, 4.46), sub=[('Und dieses Oval ist das spannendste.', 0.), ('Es steht auf Milch, Käse und Wurst …', 2.38)])}
def overlay(k, w, h, path, sub):
    s = 2; im = Image.new('RGBA', (w * s, h * s)); a = np.zeros((h * s, w * s), np.float32); y = np.linspace(0, 1, h * s)[:, None]
    a += .62 * np.clip(1 - y / .30, 0, 1) ** 1.3 + .58 * np.clip((y - .66) / .34, 0, 1) ** 1.1; g = np.zeros((h * s, w * s, 4), np.uint8); g[..., 3] = (np.clip(a, 0, .8) * 255).astype(np.uint8); im = Image.fromarray(g); d = ImageDraw.Draw(im); q = w * s / 1080
    d.multiline_text((72 * q, 150 * q), 'Diese Symbole versteht\nfast niemand', font=F('IT800', round(80 * q)), fill='white', spacing=round(6 * q)); d.multiline_text((540 * q, 1470 * q), sub, font=F('Pop500', round(47 * q)), fill='white', anchor='ma', align='center', spacing=round(12 * q))
    im.resize((w, h), Image.LANCZOS).save(path)
for k in SEL:
    fr = sorted(glob.glob(f'{ROOT}/clip_{k}/f*.png')); n = len(fr); T = n / FPS; c = C[k]; N = int(T * SR); m = np.zeros(N, np.float32); v = dec(f'{D}/voice/take2.mp3', c['v'][0], min(T, c['v'][1])); v = v / rms(v[np.abs(v) > .01]) * db(-19)
    mu = dec(f'{D}/../gruene/sfx/music_displaced.48k.wav', 34.9, T); mu = sosfilt(butter(2, 110, 'high', fs=SR, output='sos'), mu); put(m, mu / rms(mu) * db(-37), 0, 1, .01, .3)
    if k == 'S1':
        put(m, peak(dec(sfx('Cardboard Box'))), .27, 1.0); x = dec(sfx('Pasta Box'), 0, 20); e = np.convolve(np.abs(x), np.ones(2400) / 2400, 'same'); i = max(0, int(np.argmax(e)) - 4000); put(m, peak(x[i:i + int(.7 * SR)]), .27, .75, fo=.3)
        x = dec(sfx('Scanning Labels')); i = int(np.argmax(np.abs(x) > .25 * np.abs(x).max())); put(m, peak(x[max(0, i - 300):i + int(.30 * SR)]), 1.22, .34); a = dec(sfx('Migros'), 20, T); put(m, a / rms(a) * db(-40), 0, 1, .05, .3)
    if k == 'S2': put(m, peak(dec(sfx('Recorded Inside'))), .22, .85)
    if k == 'S3':
        x = dec(sfx('Flickering Neon'), 2, 12); e = np.convolve(np.abs(x), np.ones(1200) / 1200, 'same'); i = max(0, int(np.argmax(e)) - 2400); put(m, peak(x[i:i + int(.62 * SR)]), .50, .62, fo=.2); a = dec(sfx('Brussels'), 12, T); put(m, a / rms(a) * db(-33), 0, 1, .02, .3)
    if k in ('S1', 'S2'): put(m, peak(dec(sfx('Small Lid'))), 1.42 if k == 'S1' else 1.84, .36)
    put(m, v, 0, 1., .01, .12); wavfile.write(f'{ROOT}/{k}.wav', SR, np.clip(m, -1, 1))
    w, h = Image.open(fr[0]).size; I = []
    for j, (t, _) in enumerate(c['sub']): overlay(k, 1080, 1920, f'{ROOT}/ov_{k}_{j}.png', t); I += ['-i', f'{ROOT}/ov_{k}_{j}.png']
    f = '[0]scale=1080:1920:flags=lanczos,setsar=1[a0]'; 
    for j, (_, t0) in enumerate(c['sub']): t1 = c['sub'][j + 1][1] if j + 1 < len(c['sub']) else 99; f += f";[a{j}][{j + 1}]overlay=0:0:enable='gte(t,{t0})*lt(t,{t1})'[a{j + 1}]"
    na = {'S1': 'Stiltest_1_Kassenband', 'S2': 'Stiltest_2_Kuehlschrank', 'S3': 'Stiltest_3_Verpackungsstadt'}[k]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{ROOT}/clip_{k}/f%04d.png'] + I + ['-i', f'{ROOT}/{k}.wav', '-filter_complex', f + f";[{len(c['sub']) + 1}]loudnorm=I=-14:TP=-1.5:LRA=9[au]", '-map', f"[a{len(c['sub'])}]", '-map', '[au]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', f'{OUT}/{na}.mp4'], check=True)
    print(na, n, 'Bilder', round(T, 2), 's', round(os.path.getsize(f'{OUT}/{na}.mp4') / 1e6, 1), 'MB')
