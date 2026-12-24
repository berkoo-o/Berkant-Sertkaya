# Ton beider Videos als nahtloser Loop (56,72 s): python audio_symbole.py V1|V2 [Stück] (mit Stück als Hörprobe mix_V1_music_<Stück>.flac) → mix_V1_music.flac / mix_V1_fx.flac
import sys, os, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/blender'); from zeit import *
V = sys.argv[1] if len(sys.argv) > 1 else 'V1'; SR = 48000; N = round(T * SR); fx = np.zeros(N); TMP = tempfile.gettempdir()
def dec(p, a=0., d=None): r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).astype(float)
CA = {}
def s(k, a=0., d=30.):
    if (k, a) not in CA: g = [p for p in glob.glob(f'{D}/sfx/*.wav') + glob.glob(f'{D}/../gruene/sfx/*.48k.wav') if k in os.path.basename(p)]; assert g, k; CA[k, a] = dec(g[0], a, d)
    return CA[k, a]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = max(1, int(fi * SR)), max(1, int(fo * SR)); a, b = min(a, len(x)), min(b, len(x)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def hit(k, t, g, vor=.03, nach=.5, r=1., fo=.15, a=0., n=0, f=None):
    """lauteste Stelle der Aufnahme (n = nächstlautere) genau auf t; g = Spitzenpegel"""
    x = s(k, a); e = np.convolve(np.abs(x), np.ones(240) / 240, 'same')
    for _ in range(n): i = int(np.argmax(e)); e[max(0, i - int(.35 * SR)):i + int(.35 * SR)] = 0
    i = int(np.argmax(e)); j = max(0, i - int(vor * SR)); y = x[j:i + int(nach * SR)]
    if r != 1: y = resample(y, int(len(y) / r))
    if f: y = lp(y, f)
    ring(fx, fade(y / (np.abs(y).max() + 1e-9) * g, .003, fo), t - (i - j) / SR / r)
def lauf(k, t, d, g, a=0., fi=.15, fo=.25, f=None): x = s(k, a, d + 1)[:int(d * SR)]; x = lp(x, f) if f else x; ring(fx, fade(x / (np.sqrt((x ** 2).mean()) + 1e-9) * g, fi, fo), t)
wh = lambda t, g, r=1., n=2: hit('Whoosh, Soft, Short 0%d' % n, t, g, .4, .5, r, .3); pop = lambda t, g, r=1.: hit('Pop, Small Lid', t, g, .02, .3, r); ding = lambda t, g, r=1.: hit('Wine, Ding, Small', t, g, .01, .9, r, .7); karton = lambda t, g, r=1., f=None: hit('Cardboard Box', t, g, .04, .5, r, f=f)
def raus(t, g=.30, r=1.): pop(t + .10, g, r); ding(t + .42, g * .42, r)
# ---- Stimme ----
vo = np.zeros(N); P = f'{D}/voice/take2.mp3'
for a, b, v in SCHNITT: ring(vo, fade(dec(P, a, b - a), .012, .04), v)
vo = vo / np.abs(vo).max() * .9
# ---- Einstieg ----
if V == 'V1':
    wh(T - .02, .30, .8, 3); karton(.30, .74); x = s('Pasta Box', 0, 20); e = np.convolve(np.abs(x), np.ones(2400) / 2400, 'same'); i = int(np.argmax(e)); y = x[max(0, i - 3000):i + int(.75 * SR)]; ring(fx, fade(y / np.abs(y).max() * .58, .003, .35), .27); karton(.47, .30, 1.2); hit('Scanning Labels', .74, .34, .01, .22)
    for t in np.arange(0, T, 27.9): lauf('Migros', t, 28.9, .0075, 20 + t, 1., 1.)
    hit('Pasta Box', 3.30, .24, .05, .35, 1.25, .25, 0, 2); hit('Pasta Box', 6.60, .34, .10, .45, 1.1, .3, 0, 1); hit('Pasta Box', 6.95, .22, .06, .35, 1.2, .25, 0, 2)
    for k in range(1, 6): lauf('Belt Conveyor', ST[k] - WEG, WEG + .1, .035, 60., .15, .25, 1800); hit('Scanning Labels', ST[k] + .12, .26, .01, .22)
    lauf('Belt Conveyor', T - 1.15, .95, .032, 60., .15, .25, 1800); karton(9.75, .20, .9, 1200); karton(39.78, .24, .85, 1500)
else:
    hit('Refrigerator, Door Open, Recorded', .10, .74, .10, 1.1, 1., .5); hit('Dishwasher' if False else 'Wine, Put Down Gently', .62, .34, .02, .4, 1.1); hit('Fridge, Close, Soft', T - .16, .60, .25, .6, 1., .3); wh(T - 1.3, .34, .8, 3)
    lauf('Flickering Neon', .12, .5, .05, 6., .01, .3); hit('Chocolate Pudding', 3.02, .30, .10, .45, 1.08, .3); hit('Chocolate Pudding', 6.30, .40, .12, .5, 1., .3); hit('Chocolate Pudding', 6.75, .16, .05, .3, 1.15, .2, 0, 1)
    for k in range(1, 7): wh(ST[k] - .42, .30, .85 + .04 * (k % 3), 2 + k % 2)
    karton(9.80, .16, .9, 1200); karton(39.85, .20, .85, 1500)
raus(.95 if V == 'V2' else .92, .36); wh(5.05, .12, 1.1)
for i in range(3): hit('Coins Being Thrown', 7.55 + .13 * i, .15, .005, .16, 1.15 + .12 * i, .1); 
hit('glock', 8.00, .16, .005, .9, 1., .6)
# ---- Punkt: Münze ----
raus(9.92, .30, .95); wh(13.30, .26, 1.0, 3); hit('glock', 13.72, .12, .005, .9, .8, .6); hit('Coins Being Thrown', 14.36, .34, .10, 1.1, 1., .5); hit('Coins Being Thrown', 14.76, .20, .05, .8, 1.12, .4)
# ---- Dreieck ----
hit('Wine, Put Down Gently', 15.56, .26, .02, .4); raus(15.88, .30, 1.05); pop(19.74, .26, .8); karton(19.86, .22, .8, 900)
# ---- Strich ----
pop(21.88, .26, 1.05); pop(22.10, .26, .90); pop(24.96, .26, .95); pop(26.18, .28, .80); hit('Wrong Answer', 27.70, .26, .02, .42, 1., .1, 0, 0, 2600); karton(28.12, .20, 1.1); karton(28.22, .16, .95); hit('Scanning Labels', 29.20, .30, .01, .22); wh(29.95, .22, 1.05, 3); hit('Put On Clamp', 30.93, .46, .08, .5); 
# ---- Glas und Gabel ----
raus(32.80, .30, 1.0); hit('Lid, Unclip', 35.08, .34, .05, .5)
for i in range(7): hit('Apple Slice', 36.02 + .13 * i, .24 - .012 * i, .01, .25, .80 + .05 * (i % 3), .12)
pop(37.90, .26, .85); wh(38.42, .22, 1.25, 2); karton(38.56, .22, 1.2, 1500)
# ---- Oval ----
raus(40.20, .32, .9)
for i, t in enumerate((42.72, 43.22, 43.76)): karton(t + .38, .26, 1. + .08 * i, 2200)
wh(46.35, .26, .95, 3); wh(46.72, .16, 1.2, 2); pop(46.96, .26, 1.1)
hit('Touch Screen, Tap', 48.45, .24, .01, .1); ding(48.60, .15, 1.2); wh(49.35, .22, .95, 2); karton(49.72, .22, .95, 1800); pop(50.02, .20, 1.); pop(50.62, .22, .9); ding(51.0, .13, 1.1)
# ---- Frage ----
for i in range(6): pop(ST[6] - .20 + .16 * i, .22, .85 + .09 * i); 
wh(55.25, .20, 1.1, 2)
# ---- Musik: Stück, genaues Tempo, Takte je Schleife, Beginn (None = ähnlichste Stelle suchen). Das Tempo wird um höchstens 1 % auf die Videolänge gezogen ----
MUSIK = {'miles': ('Miles', 93.08, 22, 36.58, -22), 'fauna': ('fauna', 97.01, 23, 89.12, -22), 'tiny': ('Tiny Treasure', 110, 26, 64.35, -22), 'hanso': ('Hanso', 100.98, 24, 121.49, -19.5), 'displaced': ('music_displaced', 110, 26, None, -22)}
PROBE = sys.argv[2] if len(sys.argv) > 2 else ''; TITEL, BPM, TAKTE, AB, LAUT = MUSIK[PROBE or {'V1': 'fauna', 'V2': 'displaced'}[V]]   # LAUT: Anteil über 250 Hz unter der Stimme (dB)
mu = s(TITEL, 0, 400); BAR = 60 / BPM * 4; L = round(TAKTE * BAR * SR); X = int(.12 * SR); env = lambda x: lp(np.abs(x), 60); E = env(mu); best = None
for i0 in ([round(AB * SR)] if AB else range(SR * 2, len(mu) - L - 3 * SR, int(BAR / 2 * SR))):
    A = E[i0 - SR:i0 + SR:48]; c, q = max((np.corrcoef(A, E[i0 + L + q - SR:i0 + L + q + SR:48][:len(A)])[0, 1], q) for q in range(-960, 961, 48)); lv = abs(np.log(A.mean() / E[i0 + L - SR:i0 + L + SR].mean())); w = c - .5 * lv - (.4 if E[i0:i0 + L].mean() < .7 * E.mean() else 0)
    if best is None or w > best[0]: best = (w, i0, q, c)
_, i0, q, c = best; r = (L + q) / N; print(TITEL, 'ab', round(i0 / SR, 2), 's, Ähnlichkeit', round(c, 2), 'Versatz', round(q / SR * 1000), 'ms, Tempo', f'{100 * (r - 1):+.2f} %')
ro = mu[i0 - SR:i0 + L + q + SR]; ro = resample(ro, round(len(ro) / r)); o = round(SR / r); k = np.linspace(0, 1, X); a, b = ro[o:o + X], ro[o + N:o + N + X]
co = max(0, np.corrcoef(a, b)[0, 1]); print('Überblendung, Gleichlauf der Wellen', round(co, 2)); mus = ro[o:o + N].copy(); mus[:X] = (a * np.sqrt(k) + b * np.sqrt(1 - k)) / np.sqrt(1 + 2 * co * np.sqrt(k * (1 - k)))
# ---- Mischung auf dem Ring ----
T3 = lambda x: np.tile(x, 3); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)), 4); ve /= ve.max(); duck = mid(lp(1 - .42 * np.clip(ve * 6, 0, 1), 3)); msh = mid(T3(mus) - .6 * lp(T3(mus), 120, 2)); h4 = butter(4, 250, 'high', fs=SR, output='sos')
m_hi = np.sqrt(np.mean(sosfilt(h4, msh) ** 2)) * duck.mean(); v_hi = np.sqrt(np.mean(sosfilt(h4, vo)[np.abs(vo) > .004] ** 2)); mus = msh * (v_hi / m_hi) * 10 ** (LAUT / 20) * duck; fxn = fx * .66
for kind, y in [('music' + '_' * bool(PROBE) + PROBE, vo + mus + fxn), ('fx', vo + fxn)][:1 if PROBE else 2]:
    tmp = f'{TMP}/sy_{V}_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(4):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS', '-c:a', 'flac', '-sample_fmt', 's32', f'{D}/mix_{V}_{kind}.flac'], check=True); print(kind, round(lu, 2), 'LUFS')
W_ = SR // 10; r1 = lambda x: np.sqrt((x[:N // W_ * W_].reshape(-1, W_) ** 2).mean(1)); a, f_, u = r1(vo), r1(fxn), r1(mus); ref = np.percentile(a[a > 1e-3], 90); db = lambda x: 20 * np.log10(x / ref + 1e-6)
print('lauteste Geräusche gegen die Stimme (dB):', ' '.join(f'{i / 10:.1f}:{db(f_[i]):.0f}' for i in range(len(f_)) if db(f_[i]) > -9)); print('Musik im Mittel', round(db(np.sqrt((u ** 2).mean())), 1))
