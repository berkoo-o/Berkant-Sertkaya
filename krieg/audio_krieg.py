# Ton „Vorbereitet für den Krieg“ als nahtloser Loop in Stereo (65,46 s = 30 Takte bei 110 BPM):
#   python audio_krieg.py            → mix_krieg_music.flac (mit Musik) und mix_krieg_fx.flac (nur Stimme und Geräusche)
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter.
import sys, os, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); SR = 48000; T = 65.46; N = round(T * SR); TMP = tempfile.gettempdir(); fx = np.zeros((N, 2)); amb = np.zeros((N, 2))
SCHNITT = [(65.26, 68.40, 0.0), (3.30, 60.46, 3.32), (60.46, 61.28, 60.62), (61.30, 63.30, 61.42), (63.30, 65.26, 63.50)]      # Take 2: von, bis, Stelle im Video (vor „Wir nicht.“ 0,14 s mehr Luft für das Tor)
Q = {k: f'{D}/sfx/{k}.wav' for k in ('jet_echt', 'jet_whoosh_ki', 'reifen', 'gully', 'klank', 'explosion_tief', 'steine', 'schulhof', 'bahnsteig', 'zugtuer', 'bremse', 'garage', 'tropfen', 'bunkertuer', 'stahltuer', 'tor_hall', 'projektor', 'schalter', 'fassdeckel', 'ball')}
Q |= {k: f'{R}/konto/sfx/{k}.48k.wav' for k in ('cabinet', 'door', 'gate', 'switch', 'vault', 'roll', 'coins')} | {k: f'{R}/kennzeichen/sfx/{k}.48k.wav' for k in ('rev_cymbal', 'power_up', 'flicker', 'race_pass', 'paper', 'press', 'cloth')} | {k: f'{R}/wirecard/sfx/epidemic/{k}.48k.wav' for k in ('boom', 'safe_close', 'whoosh', 'door_close_heavy', 'music_displaced', 'clicks')}
def dec(p, a=0., d=None): r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, 2)
CA = {}
def s(k, a=0., d=40.):
    if (k, a, d) not in CA: CA[k, a, d] = dec(Q[k], a, d)
    return CA[k, a, d]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
def pan(x, p):
    """p von −1 (links) bis 1 (rechts); 0 lässt die Aufnahme, wie sie ist"""
    if p == 0: return x
    m = x.mean(1); w = (p + 1) * np.pi / 4; return np.stack([m * np.cos(w), m * np.sin(w)], 1) * 1.2
def tempo(x, r): return x if r == 1 else resample(x, int(len(x) / r), axis=0)
def hit(k, t, g, vor=.03, nach=.5, r=1., fo=.15, a=0., n=0, f=None, p=0., rueck=False, h=None):
    """lauteste Stelle der Aufnahme (n = nächstlautere) genau auf t; g = Spitzenpegel, r = Tonhöhe/Tempo, f/h = Tief-/Hochpass, p = Seite, rueck = rückwärts mit dem Einschlag am Ende"""
    x = s(k, a); e = np.convolve(np.abs(x).mean(1), np.ones(240) / 240, 'same')
    for _ in range(n): i = int(np.argmax(e)); e[max(0, i - int(.35 * SR)):i + int(.35 * SR)] = 0
    i = int(np.argmax(e)); j = max(0, i - int(vor * SR)); y = tempo(x[j:i + int(nach * SR)], r)
    if f: y = lp(y, f)
    if h: y = hp(y, h)
    y = fade(pan(y, p), .003, fo); y *= g / (np.abs(y).max() + 1e-9)
    if rueck: y = y[::-1]; ring(fx, y, t - (len(y) - (i - j) / r) / SR)
    else: ring(fx, y, t - (i - j) / SR / r)
def lauf(k, t, d, g, a=0., fi=.15, fo=.25, f=None, h=None, r=1., p=0., buf=None, env=None):
    """durchlaufendes Geräusch ab t über d Sekunden; g = mittlerer Pegel, env = [(Zeit ab t, Faktor), …]"""
    x = tempo(s(k, a, d * r + 1), r)[:int(d * SR)]; x = lp(x, f) if f else x; x = hp(x, h) if h else x; x = pan(x, p); x = fade(x / (np.sqrt((x ** 2).mean()) + 1e-9) * g, fi, fo)
    if env: x *= np.interp(np.arange(len(x)) / SR, [q[0] for q in env], [q[1] for q in env])[:, None]
    ring(fx if buf is None else buf, x, t)
wh = lambda t, g, r=1., p=0., n=0: hit('whoosh', t, g, .30, .35, r, .2, p=p, n=n)

# ==== Stimme ====
vo = np.zeros((N, 2))
for a, b, v in SCHNITT: ring(vo, fade(dec(f'{D}/voice/take2.mp3', a, b - a), .012, .04), v)
vo = vo / np.abs(vo).max() * .9

# ==== Landung (S1): der Jet kommt schon am Ende des Videos näher und rollt bei 2,72 s über die Kamera ====
x = tempo(s('jet_echt', 0, 16), 1.12); k = np.arange(len(x)) / SR; pk = 5.46 / 1.12; x = x / np.abs(x).max() * np.interp(k, [0, pk - 2.6, pk - .55, pk + .15, pk + .9, pk + 2.2, pk + 4.5], [.25, .45, .72, .92, .66, .22, 0.])[:, None]; ring(fx, fade(x[:int((pk + 4.5) * SR)], .8, .5) * .50, 2.78 - pk)
hit('jet_whoosh_ki', 2.76, .36, 1.0, 1.0, 1., .4); hit('jet_whoosh_ki', 2.80, .20, .9, 1.2, .62, .5, f=900)
hit('race_pass', .56, .46, .55, .5, 1.25, .3, p=-.75); hit('race_pass', .95, .20, .5, .6, 1.4, .3, p=-.9)
TL = lambda y0: .10 + .56 * (1 - np.log(y0 / 6) / np.log(250 / 6))      # wie in S1.py: wann sich das Element bei y0 Metern löst
for i, y0 in enumerate((58, 42, 30, 22, 14, 10, 6)): hit('klank', TL(y0) + .06, .16 + .055 * i, .005, .30, 1.35 - .05 * i, .2, p=(-.55, .55)[i % 2])      # Leitplanke löst sich von hinten nach vorn aus den Hülsen
for i, y0 in enumerate((30, 18, 10)): hit('gate', TL(y0) + .52, .13 + .02 * i, .02, .4, .85, .3, p=(.8, -.8)[i % 2])      # Elemente legen sich an den Fahrbahnrand
for i, u in enumerate((1.24, 1.42, 1.60)): hit('switch', u, .15 + .03 * i, .01, .25, 1.1, .15, p=(-.4, .4)[i % 2])
hit('reifen', 2.06, .46, .10, .75, 1.12, .35); hit('reifen', 2.12, .22, .06, .6, .86, .3); hit('boom', 2.02, .46, .005, .7, 1.1, .5); hit('boom', 2.74, .46, .005, 1.3, .72, .9)

# ==== Flugplatz, Leitplanke, zweiter Jet, Gullydeckel (S2) ====
for i, (u, g) in enumerate(((4.84, .52), (4.90, .24), (4.98, .12))): hit('klank', u, g, .004, .30, (1.12, 1.0, 1.2)[i], .2, p=-.35)      # ein einziges Element rastet links vorn ein und klirrt kurz nach
hit('gate', 4.85, .34, .02, .6, 1.05, .4, p=-.3)
for i, (u, g) in enumerate(((5.53, .22), (5.61, .11))): hit('klank', u, g, .004, .22, 1.30 + .12 * i, .15, p=-.4)      # und löst sich wieder
wh(5.95, .20, .85); hit('jet_whoosh_ki', 6.98, .40, .8, 1.2, .92, .6); lauf('jet_echt', 6.6, 2.6, .055, 5.0, .5, 1.4); hit('reifen', 7.98, .15, .05, .5, 1.2, .3, f=3800)
wh(8.75, .22, .80); hit('gully', 10.24, .36, .10, .40, .92, .2); lauf('bunkertuer', 10.30, .72, .045, 5.0, .06, .2, h=250, p=.35)
hit('gully', 12.98, .40, .20, .30, .80, .2); hit('klank', 13.01, .34, .004, .7, .62, .5); hit('boom', 13.02, .16, .005, .4, 1.2, .3)
# Sprengung auf „sprengen“ (14,17): Knall, kurzes Schweben, alles läuft rückwärts zurück und rastet bei 15,39 ein
hit('boom', 14.18, .54, .005, 1.0, .78, .6); lauf('explosion_tief', 14.17, .95, .085, .0, .004, .55, r=1.1); hit('steine', 14.42, .26, .08, .5, .9, .3)
hit('explosion_tief', 15.38, .34, .01, 1.0, 1.5, .8, rueck=True); hit('rev_cymbal', 15.37, .22, .75, .05, 1., .03); hit('safe_close', 15.40, .34, .03, .3, .85, .2); hit('klank', 15.40, .26, .004, .5, .70, .4)
for i in range(9): u = 15.44 + .0112 * (16 * i) ** .78 * 2.2 if i else 15.44; hit('schalter', min(u, 16.6), .34 * .84 ** i, .02, .30, .85 + .04 * i, .2, p=(-.35, .35, 0)[i % 3])
hit('gully', 16.50, .30, .10, .35, .95, .2); wh(17.05, .26, .75); hit('rev_cymbal', 17.92, .30, .95, .05, 1.1, .04); lauf('explosion_tief', 17.0, .96, .030, 6.0, .3, .05, f=300)

# ==== weitere Szenen ====
exec(open(f'{D}/audio_szenen.py', encoding='utf-8').read()) if os.path.exists(f'{D}/audio_szenen.py') else None

# ==== Musik „Displaced“: 30 Takte, Schleife an der ähnlichsten Stelle ====
mu = s('music_displaced', 0, 400); BAR = 60 / 110 * 4; X = int(.12 * SR); E = lp(np.abs(mu).mean(1), 60); best = None
for i0 in range(SR * 2, len(mu) - N - 3 * SR, int(BAR / 2 * SR)):
    A = E[i0 - SR:i0 + SR:48]; c, q = max((np.corrcoef(A, E[i0 + N + q - SR:i0 + N + q + SR:48][:len(A)])[0, 1], q) for q in range(-960, 961, 48)); lv = abs(np.log(A.mean() / E[i0 + N - SR:i0 + N + SR].mean())); w = c - .5 * lv - (.4 if E[i0:i0 + N].mean() < .7 * E.mean() else 0)
    if best is None or w > best[0]: best = (w, i0, q, c)
_, i0, q, c = best; print('Musikschleife ab', round(i0 / SR, 2), 's, Ähnlichkeit', round(c, 2)); k = np.linspace(0, 1, X)[:, None]; mus = mu[i0:i0 + N].copy(); mus[:X] = mu[i0:i0 + X] * np.sqrt(k) + mu[i0 + N + q:i0 + N + q + X] * np.sqrt(1 - k)

# ==== Mischung auf dem Ring ====
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)).mean(1), 4); ve /= ve.max(); duck = mid(lp(1 - .42 * np.clip(ve * 6, 0, 1), 3))[:, None]; fduck = mid(lp(1 - .30 * np.clip(ve * 6, 0, 1), 5))[:, None]; msh = mid(T3(mus) - .6 * lp(T3(mus), 120, 2)); h4 = butter(4, 250, 'high', fs=SR, output='sos')
hoch = lambda x: sosfilt(h4, x, axis=0); m_hi = np.sqrt(np.mean(hoch(msh) ** 2)) * duck.mean(); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * (v_hi / m_hi) * 10 ** (-22 / 20) * duck; fxn = fx * .72 * fduck + amb * .72 * duck
for kind, y in [('music', vo + mus + fxn), ('fx', vo + fxn)]:
    tmp = f'{TMP}/krieg_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(4):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS', '-c:a', 'flac', '-sample_fmt', 's32', f'{D}/mix_krieg_{kind}.flac'], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS')
W_ = SR // 10; r1 = lambda x: np.sqrt((x[:N // W_ * W_].mean(1).reshape(-1, W_) ** 2).mean(1)); a, f_, u = r1(vo), r1(fxn), r1(mus); ref = np.percentile(a[a > 1e-3], 90); db = lambda x: 20 * np.log10(x / ref + 1e-6)
print('lauteste Geräusche gegen die Stimme (dB):', ' '.join(f'{i / 10:.1f}:{db(f_[i]):.0f}' for i in range(len(f_)) if db(f_[i]) > -9)); print('Musik im Mittel', round(db(np.sqrt((u ** 2).mean())), 1))
