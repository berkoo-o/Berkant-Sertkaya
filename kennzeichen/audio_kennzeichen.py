# Ton des ganzen Videos als nahtloser Loop: python3 audio_kennzeichen.py   (im Ordner kennzeichen/) → mix_kennzeichen_music.flac / _fx.flac
# Alles liegt auf einem Ring von 52,36 s (2618 Bilder bei 50 Bildern/s = 24 Takte bei 110 BPM): Was über das Ende hinausreicht, läuft am Anfang weiter.
import sys, subprocess, os, json, numpy as np; sys.path.insert(0, '../kit'); import mix; from mix import *
E = 'wirecard/sfx/epidemic/'; I = 'israel/sfx/epidemic/'; K = 'kennzeichen/sfx/'
N = round(2618 / 50 * SR); V = 5 / 30                      # V: Blender-Zeit = Videozeit + 5 Bilder
s = lambda n: snd(K + n + '.48k.wav'); e = lambda n: snd(E + n + '.48k.wav'); isr = lambda n: snd(I + n + '.48k.wav'); fx = np.zeros(N)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def add(x, at, g=1.): ring(fx, g * x, at)                  # at in Videosekunden
def b(x, at, g=1.): add(x, at - V, g)                       # at in Blender-Sekunden
wh = e('whoosh'); WH = [(cut(wh, 0, .85, .003, .02), .293), (cut(wh, 1.45, .95, .003, .02), .263)]
def whoosh(c, g, i=0, r=1.): x, o = WH[i % 2]; b(rate(x, r), c - o / r, .75 * g)
def paper(t, a, d, g): b(cut(s('paper'), a, d, .05, .2), t, g)
wood = cut(s('wood'), .16, .34, .002, .12); boom = lambda f=400: lp(cut(e('boom'), 0, 1.5, .002, .8), f)
# ---- Stimme: letzter Satz des Takes = erster Satz des Videos, der Rest 0,16 s früher ----
def take(a, z, fi=.01, fo=.05):
    p = os.path.join(mix.TMP, 'kz_take1.wav')
    if not os.path.exists(p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/take1.mp3', '-ac', '1', '-ar', str(SR), p], check=True)
    r, x = wavfile.read(p); return cut(x.astype(float) / 32768, a, z - a, fi, fo)
vo = np.zeros(N); ring(vo, take(52.593, 56.80), 0.); ring(vo, take(4.47, 52.42), 4.47 - .16); vo = vo / np.abs(vo).max() * .9
# ---- Einstieg: Motor heult schon unter „Aber Vorsicht:“ auf, Aufprall, Steine kippen, Becken zieht auf, tiefer Schlag vor BLANK ----
b(cut(s('race_pass'), .25, 1.80, .55, .05), .47 - 1.80, .62)
b(cut(s('crash'), .42, .95, .004, .4), .47 - .074, .64); b(boom(260), .455, .52); b(cut(e('door_close_heavy'), 0, .6, .002, .25), .46, .30)
for i, t in enumerate([.54, .87, 1.17, 1.50, 1.73, 2.00, 2.40]): b(rate(wood, .80 + .065 * i), t - .02, [.40, .50, .52, .54, .56, .60, .50][i]); b(rate(boom(180), 1 + .05 * i), t - .02, .16 + .02 * i)
b(cut(s('rev_cymbal'), 1.05, 1.73, .5, .03), 4.45 - 1.71, .42); whoosh(3.35, .14, 0); b(boom(300), 4.44, .55); b(rate(cut(e('glock'), 0, 1.8, .002, .8), .5), 4.46, .10)
for t, a, d, g in [(3.05, 1.40, .60, .12), (3.65, 3.10, .65, .14), (4.85, 3.85, .75, .16), (5.55, 1.45, .55, .16)]: paper(t, a, d, g)
# ---- BLANK: Zettel kommt, roter Rahmen, Strafzettel fliegen, Stein dreht sich zu KNALB ----
paper(7.95, 5.65, .75, .22); add_pop = lambda t, g, r=1.: b(rate(cut(e('pop'), 0, .4), r), t, g); add_pop(9.46, .12, 1.0); whoosh(10.75, .16, 1)
for t, a, d, g in [(11.0, 1.40, .55, .15), (11.45, 3.10, .60, .15)]: paper(t, a, d, g)
whoosh(13.02, .22, 1, .85); b(rate(wood, .62), 13.70, .55); b(boom(260), 13.70, .40)
for t, a, d, g in [(14.55, 3.85, .75, .14), (15.15, 1.45, .55, .18), (15.50, 5.65, .75, .24)]: paper(t, a, d, g)
whoosh(15.93, .26, 0, .9)
# ---- 0-1 · NULL ----
b(lp(cut(s('rc_car'), 20.5, 1.7, .4, .7), 900), 16.0, .16)
whoosh(19.0, .15, 1); b(cut(s('power_up'), 0, 1.0, .01, .4), 20.85, .15)
for t, a, d, g in [(22.55, 1.40, .55, .14), (23.25, 3.10, .60, .15), (23.95, 5.65, .55, .15), (24.60, 3.85, .75, .14)]: paper(t, a, d, g)
# ---- Y · Eisbär ----
whoosh(25.85, .15, 0); b(lp(cut(s('rc_car'), 20.6, 1.5, .3, .6), 420), 25.95, .26); b(rate(cut(s('horn'), .02, .42, .01, .12), .5), 28.36, .10)
whoosh(30.40, .15, 1); b(rate(cut(e('glock'), 0, 1.8, .002, .8), 1.0), 31.45, .07)
# ---- Zürich: drei Hammerschläge, Münzen ----
whoosh(33.80, .15, 0)
for t, g, r in [(34.47, .75, .92), (34.81, .65, .96), (35.15, .95, .84)]: b(rate(cut(s('gavel'), .07, .6, .002, .3), r), t - .02, g)
b(cut(isr('coins_stack'), 0, 1.6, .01, .4), 35.75, .20)
# ---- Japan bei Nacht: Licht geht an, flackert bei „Tod“ ----
whoosh(38.40, .14, 1); b(cut(s('power_up'), 0, 1.4, .01, .6), 38.78, .20); fl = hp(s('flicker'), 300, 4); fl = fl / np.abs(fl).max(); b(cut(fl, 1.45, .55, .01, .08), 43.48, .42)
# ---- P 7: Münztürme, Steine hüpfen, Kamera zurück an den Start ----
whoosh(45.0, .15, 0)
for q in range(6): b(cut(isr('coin_drop'), 0, .5, .002, .2), 46.36 + .55 * q, .10 + .025 * q)
b(cut(isr('coins_stack'), 0, 1.6, .3, .5), 47.75, .20); whoosh(49.98, .15, 1)
for i in range(8): b(rate(wood, 1.28 - .06 * i), 50.02 + .10 * i + .36, .20)
whoosh(50.75, .13, 0)
# ---- Musik „Displaced“: 24 Takte, Schleife an der ähnlichsten Stelle, überblendet ----
mu = e('music_displaced'); X = int(.12 * SR); i0 = int(53.22 * SR); env = lambda x: lp(np.abs(x), 60)      # 53,22 s: Klangverlauf vor und nach der Naht am ähnlichsten (0,91), gleich laut
A = env(mu[i0 - SR:i0 + SR]); q = max(range(-960, 961, 8), key=lambda q: np.corrcoef(A[::8], env(mu[i0 + N + q - SR:i0 + N + q + SR])[::8])[0, 1]); print('Musikschleife ab 53,22 s, Versatz', round(q / SR * 1000, 1), 'ms')
k = np.linspace(0, 1, X); mus = mu[i0:i0 + N].copy(); mus[:X] = mu[i0:i0 + X] * np.sqrt(k) + mu[i0 + N + q:i0 + N + q + X] * np.sqrt(1 - k)
# ---- Mischung auf dem Ring (dreimal hintereinander filtern, die Mitte nehmen) ----
T3 = lambda x: np.tile(x, 3); mid = lambda x: x[N:2 * N]
ve = lp(np.abs(T3(vo)), 4); ve /= ve.max(); duck = mid(lp(1 - .42 * np.clip(ve * 6, 0, 1), 3)); msh = mid(T3(mus) - .6 * lp(T3(mus), 120, 2)); h4 = butter(4, 250, 'high', fs=SR, output='sos')
m_hi = np.sqrt(np.mean(sosfilt(h4, msh) ** 2)) * duck.mean(); v_hi = np.sqrt(np.mean(sosfilt(h4, vo)[vo != 0] ** 2)); mus = msh * (v_hi / m_hi) * 10 ** (-22 / 20) * duck; fxn = fx * .9 * 10 ** (-9 / 20)
for kind, y in [('music', vo + mus + fxn), ('fx', vo + fxn)]:
    tmp = os.path.join(mix.TMP, f'kz_{kind}.wav'); y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32))
    pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(3):                                     # Lautheit −14 LUFS einmessen (nur ein Umlauf)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS', '-c:a', 'flac', '-sample_fmt', 's32', f'mix_kennzeichen_{kind}.flac'], check=True); print(kind, 'LUFS', lu, 'Verstärkung', round(G, 1))
W = SR // 10; r1 = lambda x: np.sqrt((x[:N // W * W].reshape(-1, W) ** 2).mean(1)); a, f_, u = r1(vo), r1(fxn), r1(mus); ref = np.percentile(a[a > 1e-3], 90); db = lambda x: 20 * np.log10(x / ref + 1e-6)
print('lauteste Geräusche gegen die Stimme (dB):', ' '.join(f'{i / 10:.1f}:{db(f_[i]):.0f}' for i in range(len(f_)) if db(f_[i]) > -11)); print('Musik im Mittel', round(db(np.sqrt((u ** 2).mean())), 1))
