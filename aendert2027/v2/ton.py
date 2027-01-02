# Ton „Das ändert sich 2027“, Fassung 2: nahtlose Schleife (26 Takte bei 110 BPM, 56,72 s). Aufruf aus dem Projektordner: python3 aendert2027/v2/ton.py → aendert2027/mix_aendert_music.flac und mix_aendert_nomusic.flac
# Alles liegt auf einem Ring: Was am Ende ausklingt, klingt am Anfang weiter. Jede Zeile nennt Sekunde, Lautstärke gegen die Stimme (dB) und gehört zu einer sichtbaren Bewegung in src/film.js. Quellen in SOUNDS.md.
import json, subprocess, numpy as np; from scipy.signal import butter, sosfilt, lfilter, fftconvolve
SR = 48000; O = 'aendert2027/'; L = 56.72; N = round(L * SR)
from functools import lru_cache
@lru_cache(None)
def lade(p, a=0., d=None, r=1., af=''):
    f = ([af] if af else []) + ['aresample=48000'] + ([f'asetrate={48000 * r:.0f}', 'aresample=48000'] if r != 1 else [])
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', p, '-af', ','.join(f), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).astype(float)
def fi(x, art, f, o=2): return sosfilt(butter(o, f, art, fs=SR, output='sos'), x, axis=0)
def rand(x, e=.002, a=.08): x = x.copy(); n, m = max(1, int(e * SR)), max(1, min(len(x), int(a * SR))); x[:n] *= np.linspace(0, 1, n)[:len(x), None]; x[-m:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, m)))[:, None]; return x
def kw(x): return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
def laut(x, fen=.05): q = (kw(x) ** 2).sum(1); w = max(1, min(int(fen * SR), len(q) - 1)); c = np.cumsum(np.r_[0, q]); return 10 * np.log10(((c[w:] - c[:-w]) / w).max() + 1e-12)
def ring(buf, x, at): np.add.at(buf, (round(at * SR) + np.arange(len(x))) % N, x)
v = rand(lade(O + 'voice/take2.mp3', 0, None, 1, 'highpass=f=65,acompressor=threshold=-21dB:ratio=2:attack=8:release=140:knee=4'), .004, .06); vo = np.zeros((N, 2)); ring(vo, v[:N], 0)
an = fftconvolve(np.abs(vo[:, 0]) > .02, np.ones(2400), 'same') > .5; V = 10 * np.log10((kw(vo) ** 2).sum(1)[an].mean()); fx = np.zeros((N, 2))
def setz(x, at, db, pan=0., fen=.05): ring(fx, x * 10 ** ((V + db - laut(x, fen)) / 20) * np.array([1 - max(0, pan), 1 + min(0, pan)]), at)
def schlag(p, at, db, d=.5, r=1., pan=0., tief=None, hoch=None, s=.3, a=0., aus=None):
    """der Anschlag der Aufnahme liegt genau auf at"""
    x = lade(p, a, 3.2, r); m = np.abs(x).max(1); i = max(0, int(np.argmax(m > s * m.max())) - 140); x = x[i:i + int(d * SR)]; x = fi(x, 'low', tief) if tief else x; x = fi(x, 'high', hoch) if hoch else x; setz(rand(x, .001, aus or min(.25, len(x) / SR * .6)), at, db, pan, .03)
def zug(mitte, db, d=1.3, tief=1400, r=1., pan=0.): x = lade('rueckblick2026/sfx/weichzug.wav', .6, d * r + .1, r)[:int(d * SR)]; x = fi(fi(x, 'low', tief), 'high', 90); setz(x * (np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2)[:, None], mitte - d / 2, db, pan, .3)
A, KL, KR = O + 'sfx/', 'rueckblick2026/sfx/', 'krieg/sfx/'; KUPP, MUENZ, STAPEL, BOOM = A + 'kupplung.wav', A + 'muenzen4.wav', 'israel/sfx/epidemic/coins_stack.48k.wav', 'wirecard/sfx/boom.wav'
def stueck(p, a, d, at, db, r=1., pan=0., ein=.02, aus=.2, tief=None, hoch=None, fen=.2): x = lade(p, a, d * r, r)[:int(d * SR)]; x = fi(x, 'low', tief) if tief else x; x = fi(x, 'high', hoch) if hoch else x; setz(rand(x, ein, aus), at, db, pan, fen)
def stoss(at, db, r=1.2, d=.8): schlag(BOOM, at, db, d, r, tief=420)
def hell(at, db, r=1.): schlag('silvester_bilanz/sfx/schelle.wav', at, db, .45, r, hoch=500, aus=.3)
# 1 Sperrbildschirm: Karte im Anflug, drei Treffer mit echter Handy-Vibration, Karten klappen weg, das rote Zeichen wird zur Tablette
E = A + 'einstieg/'
zug(.06, -11, .5, 2600, 1.3)
for i, t in enumerate((.273, 1.364, 2.455)):
    stueck(E + 'vibr_staender.wav', (0, 1.42, 0)[i], .42, t - .01, -3.5 + .8 * i, (1, 1.04, .94)[i], 0, .004, .14, fen=.1); schlag(KR + 'fassdeckel.wav', t, -7, .3, 1.5 - .08 * i, 0, tief=1900); stoss(t, -3 + .7 * i, 1.25 - .06 * i, .7)
for i, t in enumerate((1.16, 2.25)): zug(t, -11, .42, 2600, 1.35 + .1 * i, -.1 + .2 * i)
for i, t in enumerate((3.15, 3.25, 3.35)): schlag('silvester_bilanz/sfx/karton.wav', t, -7.5 - i, .16, 1.5 + .12 * i, -.12 + .12 * i)
zug(3.56, -13, .6, 2000, 1.3); schlag(A + 'knack.wav', 3.66, -9, .22, 1.3)
# 2 Tablette: landet, rollt zur Seite, bricht, die Hälfte dockt an · Krankenbett: klappt auf, fünf Rasten, Bremse löst sich
schlag('silvester_bilanz/sfx/karton.wav', 3.92, -10, .25, 1.3, tief=2500); zug(5.21, -15, .55, 2200, 1.3); stueck('konto/sfx/roll.48k.wav', 1.7, .8, 5.60, -14, .8, .1, .15, .25, tief=2600)
schlag(A + 'knack.wav', 8.18, -1.5, .3, .72); schlag(A + 'knack.wav', 8.24, -8, .25, 1.15, .2); schlag('silvester_bilanz/sfx/karton.wav', 8.72, -6, .22, 1.5, .1)
zug(11.3, -13, .7, 1700, 1.15); schlag(KUPP, 11.72, -11, .3, 1.7, 0, hoch=300); stueck(A + 'ratsche.wav', 3.8, .55, 12.11, -6, 1.1, .2, .01, .06, hoch=250); schlag(KUPP, 12.62, -7, .3, 1.3, .2)
# 3 Zug: fährt an, der rote Waggon kuppelt an, die Schiene rollt sich ein, zwölf Monate
zug(14.3, -12, .8, 1700, 1.1); schlag(KUPP, 14.05, -9, .3, 1.3, .2); stueck(KR + 'zugtuer.wav', 5.2, 4.9, 14.3, -16, 1., 0, .8, .8, tief=1500, fen=.5); schlag(KUPP, 17.56, -2.5, .7, .82, .2); stoss(17.56, -5, 1.3, .6); zug(19.3, -11, 1.0, 1900, 1.25)
for i in range(12): schlag(A + 'uhr.wav', 19.66 + 1.68 * np.arccos(1 - 2 * (i + .5) / 12) / np.pi, -11.5, .09, 1.25 + .045 * i, -.25 + .1 * (i % 6), hoch=300, aus=.05)
schlag(KUPP, 21.34, -8, .4, 1.25, 0, hoch=150)
# 4 Brief: Papier entfaltet sich, stößt an den geschlossenen Kasten, rote Marke, Deckel auf, Brief hinein, Deckel zu
stueck(KL + 'umschlag.wav', .05, .45, 22.02, -9, 1., 0, .03, .15); schlag(A + 'metallkasten.wav', 24.545, -6, .35, .8, 0, tief=1500); schlag('silvester_bilanz/sfx/karton.wav', 25.62, -2.5, .35, .85, .15); stoss(25.62, -6, 1.5, .5)
schlag(A + 'metallkasten.wav', 26.74, -12, .18, 1.5, 0, hoch=400); stueck('superwahljahr/sfx/soundza/papier.wav', .2, .42, 26.96, -9, 1.2, 0, .03, .12); schlag(A + 'metallkasten.wav', 27.56, -3.5, .7, .95)
# 5 Wende: das Minus wird zum Plus, der Greifer dreht auf Grün und gibt zwei Münzen zurück
stoss(28.364, -1.5, 1.05, 1.2); hell(28.40, -7, .9); stueck(A + 'servo.wav', .1, .55, 29.08, -13, 1.1, -.2, .1, .15, hoch=180); stueck(A + 'druckluft.wav', .05, .4, 29.66, -12, 1.1, -.1, .005, .2)
schlag(MUENZ, 30.36, -4, .9, 1.08, .1); schlag(MUENZ, 30.98, -4, .9, 1.2, .25); zug(31.28, -12, .8, 2200, 1.3)
# 6 Lohn: der Zeiger läuft eine Stunde, der grüne Rest springt auf
for i in range(11): q = (30 * (i + 1)) / 342.7; schlag(A + 'uhr.wav', 31.66 + .84 * (np.sqrt(q / 2) if q < .5 else 1 - np.sqrt((1 - q) / 2)), -11.5, .09, 1.0, .1, hoch=250, aus=.05)
hell(32.98, -4.5, 1.1); schlag(MUENZ, 32.98, -9, .5, 1.4)
# 7 Strom: die Scheibe kippt, die Steuer stürzt ab, der Zähler rollt, sieben Münzen wachsen nach, der Anbieter hält fest und gibt frei
zug(34.66, -12, .9, 1300, .9); schlag(KR + 'klank.wav', 35.95, -5, .6, .6, -.15, tief=2400); stoss(35.95, -2.5, .95, 1.0)
for i in range(14): u = (i + .5) / 14; u = (np.cbrt(u / 4) if u < .5 else 1 - np.cbrt((1 - u) / 4)); schlag(KL + 'relais.wav', 37.28 + 1.22 * u, -14, .07, 1.3 + .01 * i, .3, hoch=400, aus=.04)
for i in range(7): schlag(MUENZ, 38.55 + i * .105, -7 + .4 * i, .2, .95 + .05 * i, -.15, aus=.12)
schlag(MUENZ, 39.22, -3.5, .9, 1.25, -.1); schlag(KUPP, 40.84, -4.5, .5, .9); stueck(A + 'druckluft.wav', .05, .45, 41.36, -9, 1., 0, .005, .25); stueck(STAPEL, 0, .5, 41.66, -7, 1.15, -.1, .01, .2)
# 8 Tanken: die Münzen schmelzen zu Sprit, der Rabatt drückt ihn nach unten und fliegt heraus, der Deckel schlägt zu, der Preis stößt von unten an
stueck(A + 'einschenken.wav', .72, .95, 42.02, -8, .85, 0, .12, .4); stueck(KL + 'unterwasser.wav', .2, .6, 43.34, -14, .9, 0, .15, .3, tief=1800); schlag(KL + 'platsch.wav', 45.08, -6.5, .7, 1.0, -.1); zug(45.42, -12, .8, 1900, 1.2, -.3)
stueck(KL + 'giessen.wav', .3, 1.45, 46.0, -14, .8, 0, .5, .12, tief=2600); schlag(KR + 'fassdeckel.wav', 47.60, -1.2, .9, .9); stoss(47.60, -1.5, 1.05, 1.0)
schlag(KR + 'fassdeckel.wav', 49.05, -9, .4, .7, 0, tief=650); schlag(KR + 'fassdeckel.wav', 50.17, -11, .4, .65, 0, tief=650); stueck(KL + 'unterwasser.wav', 2.0, 1.3, 51.0, -17, .8, 0, .4, .5, tief=1400)
# 9 Frage: Deckel hoch, sechs Themen springen heraus, schieben sich hinter das erste, dahinter klappt die erste Mitteilung auf
zug(52.72, -12, .8, 1900, 1.25); schlag(KR + 'tropfen.wav', 52.99, -8, .35, .9)
for i in range(6): schlag(MUENZ, 53.22 + i * .045, -14, .12, 1.3 + .06 * i, -.2 + .08 * i, hoch=900)
for k in range(5): schlag('silvester_bilanz/sfx/karton.wav', L - 1.26 + .06 * k, -10 + .5 * k, .12, 1.7 + .1 * k, -.3)
zug(L - .62, -11, .7, 2400, 1.2); schlag('silvester_bilanz/sfx/karton.wav', L - .76, -9, .18, 1.3)
# Musik „Displaced“: Der Film endet auf Takt 37 des Stücks und beginnt auf Takt 37, die Schleife läuft also im Stück selbst weiter. Ab Takt 2 die leichte Strophe, die auf Takt 24 (Sekunde 28,36, „Aber 2027 gibt dir …“) in den Refrain geht; einen halben Takt davor ist sie weg.
TK = 240 / 110; X = int(.03 * SR); quelle = lade('wirecard/sfx/epidemic/music_displaced.48k.wav'); quelle = quelle - fi(quelle, 'low', 95) * (1 - 10 ** (-8 / 20))
def teil(takt, von, bis): a = round(takt * TK * SR); return quelle[a + round((von) * SR) - round(von * SR):a + round((bis - von) * SR) + X], round(von * SR)
m = np.zeros((N, 2)); w1 = np.sqrt(np.linspace(0, 1, X))[:, None]
for takt, von, bis, db in ((37, 0, 2 * TK, 0), (13, 2 * TK, 12.5 * TK, 1.0), (24, 13 * TK, L, .6)):
    y, at = teil(takt, von, bis); y = y.copy() * 10 ** (db / 20); y[:X] *= w1; y[-X:] *= w1[::-1]; np.add.at(m, (at + np.arange(len(y))) % N, y)
h = fftconvolve(np.r_[an[-SR:], an, an[:SR]].astype(float), np.hanning(int(.5 * SR)) / np.hanning(int(.5 * SR)).sum(), 'same')[SR:-SR]; m *= 10 ** ((V - 14.5 - 10 * np.log10((kw(m) ** 2).sum(1).mean()) + 5.0 * (1 - h)) / 20)[:, None]
LU = lambda x: -.691 + 10 * np.log10((kw(x) ** 2).sum(1).mean() + 1e-12)
for name, y in (('music', vo + fx + m), ('nomusic', vo + fx)):
    y = y * 10 ** ((-14 - LU(y)) / 20)
    for _ in range(3): pk = np.abs(y).max(1); g = np.minimum(1, .86 / np.maximum(pk, 1e-9)); w = 480; e = np.r_[g[-w:], g, g[:w]]; g = np.array([e[a:a + 2 * w].min() for a in range(0, N, 48)]); g = np.interp(np.arange(N), np.arange(0, N, 48), fftconvolve(np.pad(g, 10, 'wrap'), np.hanning(21) / np.hanning(21).sum(), 'valid')); y = y * g[:, None]; y *= 10 ** (min(1.5, -14 - LU(y)) / 20)
    y = np.clip(y, -.95, .95); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-sample_fmt', 's16', O + f'mix_aendert_{name}.flac'], input=y.astype(np.float32).tobytes(), check=True); print(name, 'Länge', round(len(y) / SR, 3), 'Lautheit', round(LU(y), 1), 'Spitze', round(20 * np.log10(np.abs(y).max()), 1), 'Naht', np.round(np.abs(y[0] - y[-1]), 4))
e = lambda x, a, b: LU(x[int(a * SR):int(b * SR)]); print('Effekte gegen Stimme je Sekunde', [round(e(fx, a, min(L, a + 1)) - V + .691) for a in range(int(L))]); print('Musik gegen Stimme', round(LU(m) - V + .691, 1))
