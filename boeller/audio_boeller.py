# Ton „Böllerverbot“ als nahtloser Loop in Stereo (69,82 s = 32 Takte bei 110 BPM, 3491 Bilder mit 50 fps):
#   python audio_boeller.py [1|2|3]   → mix_boeller_s<Stil>_music.flac und mix_boeller_s<Stil>_fx.flac
# Der Stil bestimmt nur den Einstieg (Schritt auf Asphalt, im Schnee oder Aufprall auf der Karte), alle Stationen klingen gleich.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Zeiten hängen an voice/words_video.json.
import sys, os, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
STIL = int(sys.argv[1]) if len(sys.argv) > 1 else 1
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); SR = 48000; T = 69.82; N = round(T * SR); TMP = tempfile.gettempdir(); fx = np.zeros((N, 2)); amb = np.zeros((N, 2))
# Take 2: von, bis, Stelle im Video. Der wiederholte erste Satz (ab 68,48) steht am Anfang; vier Pausen sind 0,2 bis 0,5 s länger, gekürzt ist nichts.
SCHNITT = [(68.48, 74.96, 0.0), (7.02, 14.80, 6.96), (14.80, 42.52, 14.94), (42.52, 62.87, 43.16), (62.87, 65.54, 63.81), (65.54, 68.48, 66.88)]
Q = {k: f'{D}/sfx/soundza/{k}.wav' for k in ('berlin', 'burst', 'whistle', 'kristall', 'schnee', 'schritt', 'stiefel', 'wind', 'vantuer', 'wunderkerze', 'rollladen', 'deckel')} | {k: f'{R}/kennzeichen/sfx/{k}.48k.wav' for k in ('cloth', 'flaps', 'flicker', 'paper', 'power_up', 'race_pass', 'wood', 'rev_cymbal')} | {k: f'{R}/konto/sfx/{k}.48k.wav' for k in ('switch', 'gate')} | {k: f'{R}/krieg/sfx/{k}.wav' for k in ('explosion_tief', 'klank', 'projektor', 'schalter')} | {'boom': f'{R}/wirecard/sfx/epidemic/boom.48k.wav', 'whoosh': f'{R}/wirecard/sfx/epidemic/whoosh.48k.wav', 'stamp': f'{R}/wirecard/sfx/epidemic/stamp.48k.wav', 'music_displaced': f'{R}/wirecard/sfx/epidemic/music_displaced.48k.wav'}
def dec(p, a=0., d=None): r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, 2)
CA = {}
def s(k, a=0., d=40.):
    if (k, a, d) not in CA: CA[k, a, d] = dec(Q[k], a, d)
    return CA[k, a, d]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
def pan(x, p):
    if p == 0: return x
    m = x.mean(1); w = (p + 1) * np.pi / 4; return np.stack([m * np.cos(w), m * np.sin(w)], 1) * 1.2
tempo = lambda x, r: x if r == 1 else resample(x, int(len(x) / r), axis=0)
def hit(k, t, g, vor=.03, nach=.5, r=1., fo=.15, a=0., n=0, f=None, h=None, p=0., d=40., buf=None):
    """lauteste Stelle der Aufnahme (n = nächstlautere) genau auf t; g = Spitzenpegel, r = Tonhöhe, f/h = Tief-/Hochpass, p = Seite"""
    x = s(k, a, d); e = np.convolve(np.abs(x).mean(1), np.ones(240) / 240, 'same')
    for _ in range(n): i = int(np.argmax(e)); e[max(0, i - int(.35 * SR)):i + int(.35 * SR)] = 0
    i = int(np.argmax(e)); j = max(0, i - int(vor * SR)); y = tempo(x[j:i + int(nach * SR)], r); y = lp(y, f) if f else y; y = hp(y, h) if h else y; y = fade(pan(y, p), .003, fo); y *= g / (np.abs(y).max() + 1e-9); ring(fx if buf is None else buf, y, t - (i - j) / SR / r)
def lauf(k, t, d, g, a=0., fi=.15, fo=.25, f=None, h=None, r=1., p=0., buf=None, env=None):
    """durchlaufendes Geräusch ab t über d Sekunden; g = mittlerer Pegel, env = [(Zeit ab t, Faktor), …]"""
    x = tempo(s(k, a, d * r + 1), r)[:int(d * SR)]; x = lp(x, f) if f else x; x = hp(x, h) if h else x; x = pan(x, p); x = fade(x / (np.sqrt((x ** 2).mean()) + 1e-9) * g, fi, fo)
    if env: x *= np.interp(np.arange(len(x)) / SR, [q[0] for q in env], [q[1] for q in env])[:, None]
    ring(fx if buf is None else buf, x, t)
wh = lambda t, g, r=1., p=0., n=0: hit('whoosh', t, g, .30, .35, r, .2, p=p, n=n)
def knall(t, g, i=0, p=.35, r=1., f=None):
    """Feuerwerksschlag am Himmel mit Tiefe darunter; f = dumpf (jenseits der Grenze)"""
    hit('burst', t, g, .02, .85, r * (1., .92, 1.08, .97)[i % 4], .5, n=i % 3, p=p, f=f); hit('explosion_tief', t, g * .55, .01, .7, 1.25, .5, p=p * .5, f=f)

# ==== Stimme ====
vo = np.zeros((N, 2))
for a, b, v in SCHNITT: ring(vo, fade(dec(f'{D}/voice/take2.mp3', a, b - a), .010, .012), v)
vo = vo / np.abs(vo).max() * .9

# ==== S1 Grenze (0 bis 6,9 s): Knall im ersten Bild, Schritt auf 0,95, danach ist es drüben still ====
hit('whistle', 69.80, .16, .55, .02, 1., .02, p=.4); knall(.02, .85, 0); knall(.64, .52, 1); knall(1.37, .40, 2, f=900); knall(2.27, .34, 3, f=800); knall(3.4, .24, 0, f=700); knall(4.6, .20, 1, f=700); knall(5.8, .16, 2, f=600)
lauf('berlin', 69.0, 2.0, .050, 42., .5, .5, h=180); lauf('berlin', 70.6 - T, 5.6, .030, 45., .4, 1.6, f=800); lauf('wind', .6, 6.6, .018, 6., .9, 1.2, h=120)
if STIL == 1: hit('stiefel', .95, .80, .01, .45, .86, .2); hit('schritt', .955, .45, .01, .5, .9, .2); hit('cloth', .48, .28, .30, .35, 1., .2)
if STIL == 2: hit('schnee', .95, .85, .005, .4, .9, .15); hit('schritt', .95, .42, .005, .4, .85, .2); hit('schnee', .45, .40, .005, .4, .9, .15); hit('kristall', 2.33, .36, .004, 1.7, 1., 1.1); wh(2.18, .40, .8)
if STIL == 3: hit('explosion_tief', .95, .95, .004, 1.3, .92, .9); hit('klank', .955, .10, .004, .4, .7, .3); wh(.55, .45, 1.15)
hit('boom', .95, .45, .004, .6, 1.2, .4); hit('flaps', 1.09, .30, .05, .30, 1.2, .15); hit('switch', 2.68, .13, .01, .2, 1.15, .12)

# ==== S2 Niederlande (6,9 bis 14,8 s): Wunderkerzen, Türschild fällt auf „verboten“ (12,10) auf „Gesloten“ ====
wh(6.95, .20, .85); lauf('wunderkerze', 7.0, 7.6, .020, 3., .5, .8, h=900)
hit('wood', 12.12, .20, .02, .30, 1.15, .15); hit('klank', 12.14, .07, .004, .30, 1.6, .2, h=700); hit('flaps', 12.02, .14, .05, .25, .9, .12)
for t, g in ((13.62, .10), (14.02, .13), (14.42, .10)): hit('flaps', t, g, .04, .22, 1.35, .1)                                  # der Anhänger pendelt bei „auch bei uns?“
# ==== S3 Schweiz (14,8 bis 17,8 s): Stimmzettel gleitet auf „gestimmt“ (17,14) in den Schlitz ====
wh(14.95, .20, .9); hit('paper', 17.02, .22, .30, .30, 1.05, .15); hit('wood', 17.42, .20, .01, .35, .72, .2, f=1800)
# ==== S4 Österreich (17,8 bis 23,4 s): Stempel auf „erlaubt“ (22,58) ====
wh(17.95, .18, .85); hit('cloth', 22.35, .10, .2, .2, 1.2, .1); hit('stamp', 22.66, .50, .02, .40, 1., .2); hit('boom', 22.66, .20, .004, .4, 1.4, .3)
# ==== S5 Laden (23,4 bis 27,7 s): zweite laute Stelle, zwei Rollläden schlagen auf „kein Laden“ (26,0) und „verkaufen“ (26,95) auf ====
wh(23.55, .22, .8)
for t, p in ((26.00, -.45), (26.95, .45)):
    lauf('rollladen', t - .52, .56, .085, 16.4, .05, .04, h=220, r=1.75, p=p, env=[(0, .35), (.45, 1.), (.56, 1.)]); hit('deckel', t, .60, .01, .55, .80, .3, p=p); hit('gate', t + .01, .40, .02, .6, .85, .35, p=p); hit('boom', t, .55, .004, .8, 1.05, .5, p=p * .4)
# ==== S6 Sehtafel (27,7 bis 42,9 s): Linse rastet auf „neunundsiebzig“ ein, Lichter aus bei „Lockdown“, Tafel surrt weiter, 775 steht mit einem Schlag ====
wh(27.75, .18, .9); hit('cloth', 29.45, .09, .25, .2, 1.3, .12); hit('klank', 29.72, .16, .004, .30, 1.45, .2); hit('switch', 29.73, .16, .01, .25, .95, .12)
for i, t in enumerate((33.36, 33.72, 34.08)): hit('schalter', t, .20 - .03 * i, .02, .35, .95 - .06 * i, .2, p=(-.5, .5, 0)[i])
lauf('projektor', 34.75, 1.62, .045, 2., .25, .12); hit('boom', 36.36, .52, .004, .9, .95, .6); hit('klank', 36.36, .18, .004, .5, .65, .4); hit('power_up', 38.75, .13, .6, .6, .7, .5)
# ==== S7 Grablichter (42,9 bis 49,7 s): nichts, die Musik geht zurück ====
# ==== S8 Schwarzmarkt und Nachbarn (49,7 bis 57,4 s): Schiebetür fährt auf „Schwarzmarkt“ (51,68) an ====
wh(49.75, .18, .85); lauf('vantuer', 50.98, .95, .075, 3.55, .03, .10, p=-.1); hit('vantuer', 51.80, .30, .02, .30, .95, .15); hit('flicker', 51.95, .10, .1, .4, 1., .2)
wh(52.75, .14, .9); lauf('berlin', 54.6, 3.2, .022, 60., .8, .8, f=2500); knall(55.42, .16, 1, .3, 1., 2200); knall(56.5, .12, 2, -.3, 1., 2000)
# ==== S9 Haus mit 100 Fenstern (57,4 bis 63,6 s): drei Lichtschalter, danach steigen wieder Raketen ====
wh(57.45, .18, .9); hit('schalter', 58.62, .34, .02, .30, .85, .2); hit('power_up', 58.95, .12, .3, .7, 1., .5); hit('schalter', 59.98, .24, .02, .30, 1., .2, p=.3); hit('schalter', 60.62, .18, .02, .30, 1.15, .2, p=-.3)
hit('whistle', 61.75, .12, .5, .25, 1.05, .1, p=.3); knall(62.02, .30, 0, .3); knall(62.75, .22, 1, -.2); lauf('berlin', 61.6, 7.6, .024, 80., .8, .4, h=180)
# ==== S10 zurück an der Grenze (63,6 bis 69,8 s): JA und NEIN flackern an und gehen wieder aus ====
wh(63.65, .16, .9)
for t, p in ((65.14, -.4), (65.86, .4)): hit('flicker', t, .16, .02, .35, 1., .15, p=p); hit('switch', t, .16, .01, .2, 1., .12, p=p)
hit('switch', 68.42, .12, .01, .2, .85, .12)

# ==== Musik „Displaced“: 32 Takte, Schleife an der ähnlichsten Stelle ====
mu = s('music_displaced', 0, 400); BAR = 60 / 110 * 4; X = int(.12 * SR); E = lp(np.abs(mu).mean(1), 60); best = None
for i0 in range(SR * 2, len(mu) - N - 3 * SR, int(BAR / 2 * SR)):
    A = E[i0 - SR:i0 + SR:48]; c, q = max((np.corrcoef(A, E[i0 + N + q - SR:i0 + N + q + SR:48][:len(A)])[0, 1], q) for q in range(-960, 961, 48)); lv = abs(np.log(A.mean() / E[i0 + N - SR:i0 + N + SR].mean())); w = c - .5 * lv - (.4 if E[i0:i0 + N].mean() < .7 * E.mean() else 0)
    if best is None or w > best[0]: best = (w, i0, q, c)
_, i0, q, c = best; print('Musikschleife ab', round(i0 / SR, 2), 's, Ähnlichkeit', round(c, 2)); k = np.linspace(0, 1, X)[:, None]; mus = mu[i0:i0 + N].copy(); mus[:X] = mu[i0:i0 + X] * np.sqrt(k) + mu[i0 + N + q:i0 + N + q + X] * np.sqrt(1 - k)

# ==== Mischung auf dem Ring ====
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)).mean(1), 4); ve /= ve.max(); duck = mid(lp(1 - .42 * np.clip(ve * 6, 0, 1), 3))[:, None]; fduck = mid(lp(1 - .30 * np.clip(ve * 6, 0, 1), 5))[:, None]; msh = mid(T3(mus) - .6 * lp(T3(mus), 120, 2)); h4 = butter(4, 250, 'high', fs=SR, output='sos')
hoch = lambda x: sosfilt(h4, x, axis=0); m_hi = np.sqrt(np.mean(hoch(msh) ** 2)) * duck.mean(); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * (v_hi / m_hi) * 10 ** (-22 / 20) * duck; mus *= np.interp(np.arange(N) / SR, [0, 42.9, 43.7, 49.0, 49.9, T], [1, 1, .5, .5, 1, 1])[:, None]; fxn = fx * .72 * fduck + amb * .72 * duck
for kind, y in [('music', vo + mus + fxn), ('fx', vo + fxn)]:
    tmp = f'{TMP}/boeller{STIL}_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(4):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS', '-c:a', 'flac', '-sample_fmt', 's32', f'{D}/mix_boeller_s{STIL}_{kind}.flac'], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS')
W_ = SR // 10; r1 = lambda x: np.sqrt((x[:N // W_ * W_].mean(1).reshape(-1, W_) ** 2).mean(1)); a, f_, u = r1(vo), r1(fxn), r1(mus); ref = np.percentile(a[a > 1e-3], 90); db = lambda x: 20 * np.log10(x / ref + 1e-6)
print('lauteste Geräusche gegen die Stimme (dB):', ' '.join(f'{i / 10:.1f}:{db(f_[i]):.0f}' for i in range(len(f_)) if db(f_[i]) > -9)); print('Musik im Mittel', round(db(np.sqrt((u ** 2).mean())), 1))
