# Ton „Das ändert sich 2027“: nahtlose Schleife (26 Takte bei 110 BPM, auf 56,72 s geschnitten). Aufruf aus dem Projektordner: python3 aendert2027/ton.py   → aendert2027/mix_aendert_music.flac und mix_aendert_nomusic.flac
# Alles liegt auf einem Ring: Was am Ende ausklingt, klingt am Anfang weiter. Zeiten kommen aus src/zeit.js, Quellen der Geräusche stehen in SOUNDS.md.
import json, subprocess, numpy as np; from scipy.signal import butter, sosfilt, lfilter
SR = 48000; O = 'aendert2027/'
z = json.loads(subprocess.run(['node', '--input-type=module', '-e', "const m=await import('./aendert2027/src/zeit.js');console.log(JSON.stringify({T:m.T,L:m.L}))"], capture_output=True, check=True).stdout); T, L = z['T'], z['L']; N = round(L * SR)
def lade(p, a=0., d=None, r=1., af=''):
    f = ([af] if af else []) + ['aresample=48000'] + ([f'asetrate={48000 * r:.0f}', 'aresample=48000'] if r != 1 else [])
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', p, '-af', ','.join(f), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).astype(float)
def fi(x, art, f, o=2): return sosfilt(butter(o, f, art, fs=SR, output='sos'), x, axis=0)
def rand(x, e=.002, a=.08): x = x.copy(); n, m = max(1, int(e * SR)), max(1, min(len(x), int(a * SR))); x[:n] *= np.linspace(0, 1, n)[:len(x), None]; x[-m:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, m)))[:, None]; return x
def kw(x): return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
def laut(x, fen=.05): q = (kw(x) ** 2).sum(1); w = max(1, min(int(fen * SR), len(q) - 1)); c = np.cumsum(np.r_[0, q]); return 10 * np.log10(((c[w:] - c[:-w]) / w).max() + 1e-12)
def ring(buf, x, at): np.add.at(buf, (round(at * SR) + np.arange(len(x))) % N, x)
v = rand(lade(O + 'voice/take2.mp3', 0, None, 1, 'highpass=f=65,acompressor=threshold=-21dB:ratio=2:attack=8:release=140:knee=4'), .004, .06); vo = np.zeros((N, 2)); ring(vo, v[:N], 0)
an = np.convolve(np.abs(vo[:, 0]) > .02, np.ones(2400), 'same') > 0; V = 10 * np.log10((kw(vo) ** 2).sum(1)[an].mean()); fx = np.zeros((N, 2))
def setz(x, at, db, pan=0., fen=.05): ring(fx, x * 10 ** ((V + db - laut(x, fen)) / 20) * np.array([1 - max(0, pan), 1 + min(0, pan)]), at)
def schlag(p, at, db, d=.5, r=1., pan=0., tief=None, hoch=None, s=.3, a=0., aus=None):
    """der Anschlag der Aufnahme liegt genau auf at"""
    x = lade(p, a, None, r); m = np.abs(x).max(1); i = max(0, int(np.argmax(m > s * m.max())) - 140); x = x[i:i + int(d * SR)]; x = fi(x, 'low', tief) if tief else x; x = fi(x, 'high', hoch) if hoch else x; setz(rand(x, .001, aus or min(.25, len(x) / SR * .6)), at, db, pan, .03)
def zug(mitte, db, d=1.3, tief=1400, r=1., pan=0.): x = lade('rueckblick2026/sfx/weichzug.wav', .6, d * r + .1, r)[:int(d * SR)]; x = fi(fi(x, 'low', tief), 'high', 90); setz(x * (np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2)[:, None], mitte - d / 2, db, pan, .3)
E, KL, C = 'israel/sfx/epidemic/', 'rueckblick2026/sfx/', 'konto/sfx/coins.48k.wav'; POP = 'wirecard/sfx/epidemic/pop.48k.wav'; DING = 'nichtwaehlen/sfx/soundza/kasse_ding.wav'; STOFF = 'kennzeichen/sfx/cloth.48k.wav'; HOLZ = 'kennzeichen/sfx/wood.48k.wav'; RG = np.random.default_rng(4)
def ding(at, db, r=1., d=1.1): x = lade(DING, 0, None, r); i = int(np.argmax(np.abs(x[:int(SR / r)]).max(1))); i = max(0, int(.60 / r * SR)); y = x[i:i + int(d * SR)]; setz(rand(fi(y, 'high', 400), .004, .5), at, db, .1, .05)
# 1 die Tasche: dreimal Griff (Stoff, dumpfer Stoß, Münzen klirren), 5: zweimal hinein
for i, t in enumerate(T['griff']):
    zug(t - .10, -7, .62, 2600, 1.5, .1 * (i - 1)); schlag(STOFF, t, -2, .4, .8); schlag(HOLZ, t, -1, .3, .55, tief=900); schlag('wirecard/sfx/boom.wav', t, 0, .9, 1.2, tief=420)
    x = lade(C, .82 + .25 * i, .85, 1.05); setz(rand(x, .01, .4), t + .04, -1.5 - i * .5, .12 * (i - 1)); schlag(E + 'coin_drop.48k.wav', t + .98, -7, .28, 1.1, .2 * (i - 1))
for i, t in enumerate(T['gabe']): zug(t - .12, -11, .7, 2200, 1.3); schlag(STOFF, t, -6, .4, .9); x = lade(C, .85 + .5 * i, 1.0, 1.15); setz(rand(x, .01, .5), t, -3, .1 - .2 * i)
ding(T['gabe'][1] + .15, -9, 1.12)
for a, b in T['fahrt']: zug((a + b) / 2 - .04, -11, 1.15, 1500, 1.1)
schlag('rueckblick2026/sfx/klack.wav', T['fahrt'][0][1] + .62, -8, .12, .9, 0, hoch=200)        # Tablette wird herausgedrückt
# 2 Apotheke und Krankenhaus: nur die Zusatzmünzen klingen kräftig, die Reihen ganz leise
for t0 in (T['alt'], T['neu']): [schlag(POP, t0 + i * .09 * (1 if t0 == T['alt'] else .67), -16, .12, 1.0 + .05 * i, -.3 + .1 * i) for i in range(5)]
for i in range(3): schlag(E + 'coin_drop.48k.wav', T['rot'] + i * .21, -4, .28, 1. + .06 * i, .15 + .1 * i)
schlag(HOLZ, T['kh'], -9, .25, .8); [schlag(E + 'coin_drop.48k.wav', T['khNeu'] + .1 + i * .09, -7, .25, 1.15 + .04 * i, .1 + .08 * i) for i in range(5)]
# 3 Ticket: Zahl rollt, zwölf Monate
schlag(KL + 'relais.wav', T['preis'] + .05, -6, .2, .8); schlag(KL + 'schalter_schwer.wav', T['preis'] + .42, -6, .5, .9); st = (T['monat'][1] - T['monat'][0]) / 12
for i in range(12): schlag(KL + 'klack.wav', T['monat'][0] + i * st, -11, .10, .95 + .035 * i, -.25 + .1 * (i % 6), hoch=220, aus=.05)
schlag(KL + 'schalter_schwer.wav', T['monat'][1] - st + .02, -6, .6, .8)
# 4 Brief: alte Marke ab, neue Marke drauf, Poststempel
x = lade('superwahljahr/sfx/soundza/papier.wav', .1, .6, 1.25); setz(rand(x, .01, .15), T['marke'] - .60, -9, .1); schlag('abschiebung/sfx/stamp.48k.wav', T['marke'], 1, .5, .9, .1); schlag('wirecard/sfx/boom.wav', T['marke'], -3, .7, 1.4, tief=420); schlag('abschiebung/sfx/stamp.48k.wav', T['marke'] + .42, -7, .4, 1.25, -.05); schlag(KL + 'klack.wav', T['markeAlt'] + .1, -11, .12, .8, -.2)
# 6 Lohn, 7 Strom
for i in range(4): schlag('silvester_bilanz/sfx/tick.wav', T['uhr'][0] + .10 + i * .36, -14, .09, 1., -.25)
ding(T['lohn'] + .25, -6, 1.0); x = lade(C, 1.6, .7, 1.25); setz(rand(x, .05, .4), T['woche'] + .02, -13, 0)
x = lade('kennzeichen/sfx/power_up.48k.wav', 0, 1.1, .9)[::-1]; setz(rand(fi(x, 'low', 3500), .05, .1), T['faellt'][0] - .1, -9); schlag(HOLZ, T['faellt'][1] - .24, -4, .3, .6, -.15)
za = np.linspace(0, 1, 15)
for i, q in enumerate(za): u = .5 - np.sin(np.arcsin(1 - 2 * q) / 3); schlag(KL + 'klack.wav', T['zaehler'][0] + .12 + u * (T['zaehler'][1] - T['zaehler'][0] - .35), -13, .08, 1.25, .25, hoch=300, aus=.04)
ding(T['siebzig'], -6, 1.12); schlag(KL + 'klack.wav', T['wenn'] + .02, -9, .12, .75); schlag(KL + 'relais.wav', T['an'], -3, .2, 1.1, .2); ding(T['an'] + .05, -12, 1.3, .7)
# 8 Tankstelle: Schild fällt, Deckel schlägt zu, Deckel bewegt sich
schlag(HOLZ, T['rabatt'], -5, .3, .9, .15); zug(T['rabatt'] + .32, -8, .7, 1800, .9, .2); schlag('krieg/sfx/klank.wav', T['deckel'] + .02, -1, .6, .75); schlag('wirecard/sfx/boom.wav', T['deckel'] + .02, 1, .9, 1.1, tief=420); zug(T['wandert'] + .5, -14, 1.3, 900, .9)
for i in range(6): schlag(POP, T['wahl'] - .42 + i * .07, -13, .12, .95 + .05 * i, -.2 if i % 2 == 0 else .2)
# Musik „Displaced“: 26 Takte ab Takt 9, Nahtstelle überblendet; Sub-Bass abgesenkt, sanft unter der Stimme
M0 = 8 * 240 / 110; k = int(.030 * SR); m = lade('wirecard/sfx/epidemic/music_displaced.48k.wav', M0, L + .2); b = m[N:N + k].copy(); m = m[:N]; w = np.linspace(0, 1, k)[:, None]; m[:k] = m[:k] * np.sqrt(w) + b * np.sqrt(1 - w); m = m - fi(np.concatenate([m[-SR:], m]), 'low', 110)[SR:] * .6
h = np.convolve(np.r_[an[-SR:], an, an[:SR]].astype(float), np.hanning(int(.5 * SR)) / np.hanning(int(.5 * SR)).sum(), 'same')[SR:-SR]; m *= 10 ** ((V - 15.5 - 10 * np.log10((kw(m) ** 2).sum(1).mean()) + 4.0 * (1 - h)) / 20)[:, None]
LU = lambda x: -.691 + 10 * np.log10((kw(x) ** 2).sum(1).mean() + 1e-12)
for name, y in (('music', vo + fx + m), ('nomusic', vo + fx)):
    y = y * 10 ** ((-14 - LU(y)) / 20)
    for _ in range(3): pk = np.abs(y).max(1); g = np.minimum(1, .86 / np.maximum(pk, 1e-9)); w = 480; e = np.r_[g[-w:], g, g[:w]]; g = np.array([e[a:a + 2 * w].min() for a in range(0, N, 48)]); g = np.interp(np.arange(N), np.arange(0, N, 48), np.convolve(np.pad(g, 10, 'wrap'), np.hanning(21) / np.hanning(21).sum(), 'valid')); y = y * g[:, None]; y *= 10 ** (min(1.5, -14 - LU(y)) / 20)
    y = np.clip(y, -.95, .95); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-sample_fmt', 's16', O + f'mix_aendert_{name}.flac'], input=y.astype(np.float32).tobytes(), check=True); print(name, 'Länge', round(len(y) / SR, 3), 'Lautheit', round(LU(y), 1), 'Spitze', round(20 * np.log10(np.abs(y).max()), 1), 'Naht', np.round(np.abs(y[0] - y[-1]), 4))
e = lambda x, a, b: LU(x[int(a * SR):int(b * SR)]); print('Effekte gegen Stimme je Sekunde', [round(e(fx, a, min(L, a + 1)) - V + .691) for a in range(int(L))]); print('Musik gegen Stimme', round(LU(m) - V + .691, 1))
