# Ton des ganzen Videos als nahtloser Loop: python3 audio_konto.py   (im Ordner konto/) → mix_konto_music.flac / _fx.flac
# Alles liegt auf einem Ring von 52,36 s (24 Takte bei 110 BPM, 2618 Bilder bei 50 Bildern/s): Was über das Ende hinausreicht, läuft am Anfang weiter.
import sys, subprocess, os, json, numpy as np; sys.path.insert(0, '../kit'); import mix; from mix import *
E = 'wirecard/sfx/epidemic/'; I = 'israel/sfx/epidemic/'; K = 'kennzeichen/sfx/'; O = 'konto/sfx/'
N = round(2618 / 50 * SR); L = lambda d: (lambda n: snd(d + n + '.48k.wav')); e, isr, kz, ko = L(E), L(I), L(K), L(O); fx = np.zeros(N)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def b(x, at, g=1.): ring(fx, g * x, at)
def auf(x, a, d, spitze, at, g=1., r=1., fi=.004, fo=.12): b(rate(cut(x, a, d, fi, fo), r), at - (spitze - a) / r, g)      # Ausschnitt so legen, dass die Spitze genau auf „at“ sitzt
wh = e('whoosh'); WH = [(cut(wh, 0, .85, .003, .02), .293), (cut(wh, 1.45, .95, .003, .02), .263)]
def whoosh(c, g, i=0, r=1.): x, o = WH[i % 2]; b(rate(x, r), c - o / r, .75 * g)
boom = lambda f=400: lp(cut(e('boom'), 0, 1.5, .002, .8), f); glock = lambda t, g, r=1.: b(rate(cut(e('glock'), 0, 1.8, .002, .8), r), t, g); pop = lambda t, g, r=1.: b(rate(cut(e('pop'), 0, .4), r), t, g)
fach = lambda t, g, r=1.: auf(ko('cabinet'), .28, .34, .375, t, g, r); klong = lambda t, g, r=1.: auf(ko('door'), .13, .60, .326, t, g, r); papier = lambda t, a, d, g: b(cut(kz('paper'), a, d, .05, .2), t, g)
muenzen = lambda t, a, d, g, fi=.10, fo=.5, r=1.: b(rate(cut(ko('coins'), a, d, fi, fo), r), t, g); muenze = lambda t, g, r=1.: b(rate(cut(isr('coin_drop'), 0, .28, .002, .12), r), t, g)
# ---- Stimme: letzter Satz des Takes = erster Satz des Videos, der Rest mit etwas längeren Pausen zwischen den Szenen ----
def take(a, z, fi=.01, fo=.05):
    p = os.path.join(mix.TMP, 'ko_take1.wav')
    if not os.path.exists(p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/take1.mp3', '-ac', '1', '-ar', str(SR), p], check=True)
    r, x = wavfile.read(p); return cut(x.astype(float) / 32768, a, z - a, fi, fo)
vo = np.zeros(N); ring(vo, take(51.36, 54.25), -.05)
for a, z, d in [(3.08, 15.36, 0.), (15.36, 32.20, .20), (32.20, 40.57, .45), (40.57, 48.10, .65), (48.10, 51.24, .96)]: ring(vo, take(a, z), a + d)
vo = vo / np.abs(vo).max() * .9
# ---- Einstieg: Lampe um Lampe erlischt auf den Zuschauer zu, tiefer Schlag im Dunkeln, das Goldfach springt auf, Münzen, Herzschlag ----
for k in range(11, 0, -1): q = (11 - k) / 10; t = .05 + .97 * q ** .92; b(rate(cut(ko('switch'), .03, .16 + .5 * (k == 1), .003, .10), 1.10 - .22 * q), t - .035, .42 + .20 * q ** 1.6)
b(boom(240), 1.00, .55); auf(ko('vault'), .20, 1.1, .33, 1.17, .42, fo=.5); b(boom(320), 1.17, .46); muenzen(1.20, .92, 1.75, .32, .04, .7); glock(1.24, .10, .5)
for t, g in [(1.36, .62), (1.56, .50), (2.20, .62), (2.40, .50)]: b(cut(ko('heart'), .04, .30, .003, .1), t - .05, g)
# ---- Licht geht an · Miete · Streaming ----
b(cut(kz('power_up'), 0, 1.0, .01, .4), 2.74, .13); whoosh(3.05, .15, 0); fach(3.12, .40); fach(4.07, .36, 1.12)
for i in range(4): muenze(3.62 + .22 * i, .16, 1 + .05 * i); muenze(4.80 + .19 * i, .15, 1.1 + .05 * i)
# ---- Bank: Fach auf, Brief landet · Gitter · Finanzamt ----
fach(5.77, .38, .92); papier(7.55, 1.40, .55, .16); papier(8.30, 5.65, .50, .20); klong(8.73, .16, 1.3); fach(8.97, .26, 1.05); fach(9.17, .22, 1.15)
auf(ko('gate'), .16, .95, .30, 10.17, .62, 1.12, fo=.5); auf(ko('gate'), .16, 1.1, .30, 10.87, .70, .96, fo=.6); b(boom(220), 10.87, .30)
whoosh(12.10, .16, 1); fach(12.32, .34, .95); papier(13.0, 3.10, .55, .14); klong(14.06, .16, 1.25); klong(14.72, .44, .80); b(boom(260), 14.72, .32)
# ---- Erben · Partner · zwei von drei ----
fach(15.47, .32, .9); muenzen(15.55, .95, 2.0, .24, .2, .7); whoosh(18.0, .13, 0); fach(17.97, .30, .85); klong(18.35, .16, .7)
whoosh(21.30, .18, 1); b(boom(260), 21.80, .34)
for i in range(9): fach(21.80 + .078 * i, .36 - .012 * i, .92 + .035 * i)
# ---- alles wird geerbt: Foto, Vertrag, Schulden · Sanduhr ----
whoosh(24.15, .15, 0); fach(24.47, .32); pop(25.80, .15, 1.0); pop(26.55, .08, 1.15); fach(26.47, .30, 1.1); fach(28.22, .40, .85); b(boom(260), 28.34, .36)
for t, a, d, g in [(28.32, 5.65, .55, .34), (28.60, 1.40, .55, .28), (28.92, 3.10, .60, .26), (29.30, 3.85, .70, .20)]: papier(t, a, d, g)
fach(29.77, .32, .95); glock(30.45, .06, 1.0)
# ---- ohne Erben: sechs Fächer, Doppeltür des Landes, Münzstrom ----
for i, t in enumerate([32.75, 33.10, 33.45, 33.75, 34.0, 34.25]): fach(t + .02, .32 + .015 * i, .90 + .05 * i)
auf(e('door_open'), 0, 1.5, .10, 34.68, .42, .85, fo=.7); b(boom(240), 34.66, .40); muenzen(35.55, .85, 3.2, .26, .5, .9); muenzen(37.9, 1.0, 2.9, .24, .5, 1.1, .94)
# ---- vergessen: knarrende Tür · Tresortür: Rad dreht, Riegel, Flügel gehen auf, Fahrt hindurch ----
glock(38.95, .09, .75); b(boom(260), 38.95, .30)
whoosh(41.35, .14, 1); b(rate(cut(isr('creak'), 0, .46, .02, .1), .8), 42.03, .24); fach(42.07, .20, .8); muenze(43.2, .07, .9)
for i, t in enumerate([44.70, 44.95, 45.15, 45.35, 45.55, 45.75, 45.95]): fach(t + .02, .22, .88 + .04 * i); muenze(t + .10, .06, .9 + .03 * i)
for i in range(7): b(rate(cut(ko('switch'), .03, .16, .003, .10), 1.05 - .03 * i), 46.78 + .22 * i, .10)
whoosh(47.65, .13, 0); b(lp(cut(ko('roll'), .2, 1.1, .2, .3), 1500), 48.72, .30); auf(ko('vault'), .20, 1.9, .33, 49.78, .55, .85, fo=.9); b(boom(240), 49.76, .45); whoosh(51.55, .17, 1, .85)
# ---- Musik „Displaced“: 24 Takte, Schleife an der ähnlichsten Stelle, überblendet ----
mu = e('music_displaced'); X = int(.12 * SR); i0 = int(53.22 * SR); env = lambda x: lp(np.abs(x), 60)      # 53,22 s: Klangverlauf vor und nach der Naht am ähnlichsten (0,91), gleich laut
A = env(mu[i0 - SR:i0 + SR]); q = max(range(-960, 961, 8), key=lambda q: np.corrcoef(A[::8], env(mu[i0 + N + q - SR:i0 + N + q + SR])[::8])[0, 1]); print('Musikschleife ab 53,22 s, Versatz', round(q / SR * 1000, 1), 'ms')
k = np.linspace(0, 1, X); mus = mu[i0:i0 + N].copy(); mus[:X] = mu[i0:i0 + X] * np.sqrt(k) + mu[i0 + N + q:i0 + N + q + X] * np.sqrt(1 - k)
# ---- Mischung auf dem Ring (dreimal hintereinander filtern, die Mitte nehmen) ----
T3 = lambda x: np.tile(x, 3); mid = lambda x: x[N:2 * N]
ve = lp(np.abs(T3(vo)), 4); ve /= ve.max(); duck = mid(lp(1 - .42 * np.clip(ve * 6, 0, 1), 3)); msh = mid(T3(mus) - .6 * lp(T3(mus), 120, 2)); h4 = butter(4, 250, 'high', fs=SR, output='sos')
m_hi = np.sqrt(np.mean(sosfilt(h4, msh) ** 2)) * duck.mean(); v_hi = np.sqrt(np.mean(sosfilt(h4, vo)[vo != 0] ** 2)); mus = msh * (v_hi / m_hi) * 10 ** (-22 / 20) * duck; fxn = fx * .9 * 10 ** (-9 / 20)
for kind, y in [('music', vo + mus + fxn), ('fx', vo + fxn)]:
    tmp = os.path.join(mix.TMP, f'ko_{kind}.wav'); y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32))
    pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(3):                                     # Lautheit −14 LUFS einmessen (nur ein Umlauf)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS', '-c:a', 'flac', '-sample_fmt', 's32', f'mix_konto_{kind}.flac'], check=True); print(kind, 'LUFS', lu, 'Verstärkung', round(G, 1))
W = SR // 10; r1 = lambda x: np.sqrt((x[:N // W * W].reshape(-1, W) ** 2).mean(1)); a, f_, u = r1(vo), r1(fxn), r1(mus); ref = np.percentile(a[a > 1e-3], 90); db = lambda x: 20 * np.log10(x / ref + 1e-6)
print('lauteste Geräusche gegen die Stimme (dB):', ' '.join(f'{i / 10:.1f}:{db(f_[i]):.0f}' for i in range(len(f_)) if db(f_[i]) > -11)); print('Musik im Mittel', round(db(np.sqrt((u ** 2).mean())), 1))
