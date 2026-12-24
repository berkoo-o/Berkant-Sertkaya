# Ton „Superwahljahr 2027“ als nahtlose Schleife in Stereo (32 Takte bei 110 BPM = 69,818 s = plan.L):
#   python3 audio_superwahljahr.py            → mix_superwahljahr_music.flac (mit Musik) und mix_superwahljahr_fx.flac (nur Stimme und Geräusche)
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Alle Zeiten kommen aus blender/plan.py; Quellen und Ablauf stehen in SOUNDS.md.
import sys, os, re, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.dont_write_bytecode = True; sys.path.insert(0, f'{D}/blender'); import plan as P
SR = 48000; N = round(P.L * SR); L = N / SR; TMP = tempfile.gettempdir(); fx = np.zeros((N, 2)); PLAN = []
Z = f'{D}/sfx/soundza/'; E = f'{R}/wirecard/sfx/epidemic/'
Q = {k: f'{Z}{k}.wav' for k in ('saege_a', 'saege_c', 'krach', 'bruch', 'kiste', 'einsturz', 'stuhl_schieben', 'stuhl_knarzt', 'diele', 'papier')}
Q |= {'holzfall': f'{R}/nichtwaehlen/sfx/soundza/holzfall.wav', 'stempel': f'{R}/abschiebung/sfx/soundza-traditional-rubber-stamp.wav', 'whoosh': E + 'whoosh.48k.wav', 'boom': E + 'boom.48k.wav', 'musik': E + 'music_displaced.48k.wav'}
CA = {}
def s(k):
    if k not in CA: CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p):                                              # −1 links … 1 rechts; 0 lässt die Aufnahme, wie sie ist
    if p == 0: return x
    m = x.mean(1); w = (p + 1) * np.pi / 4; return np.stack([m * np.cos(w), m * np.sin(w)], 1) * 1.414
rms = lambda x, w: np.sqrt(np.convolve((x ** 2).mean(1), np.ones(int(w * SR)) / int(w * SR), 'same').clip(0))

# ==== Stimme (schon als Schleife geschnitten, Beginn bei t = 0) ====
vo = s(f'{D}/voice/stimme.flac').copy(); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo *= .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

def add(k, t, db, a=0., d=.5, fi=.003, fo=.12, r=1., p=0., f=None, h=None, was=None, tief=False, zu=None):
    """Ausschnitt a … a + d der Aufnahme k ab t; db = lautestes 50-ms-Stück gegen die Stimme (tief: über das ganze Band statt 200–8000 Hz gemessen); r = Tonhöhe/Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf"""
    x = s(k)[int(a * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h, 4 if h and h > 150 else 2) if h else (x if tief else hp(x, 70)); x = fade(pan(x, p), fi, fo)
    if zu: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
    pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * VREF * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 8000), .05).max() + 1e-9); ring(fx, x, t)
    if was: PLAN.append((t % L, k, db, was))
def whoosh(mitte, db, dauer, was):                          # die zwei Schwünge der Aufnahme haben ihre Spitze bei 0,293 und 1,713 s
    r = .85 / dauer; add('whoosh', mitte - .293 / r, db, 0., .85, .02, .10, r, f=5200, h=200, was=was)

# ==== Säge: ein Zug je 0,30 s (hin und zurück 0,60 s), Beginn der Züge bei t = L − 0,3·k, also genau auf der Nahtstelle und bei 0,00 und 0,30; wie cos(2π·t/ZUG) in sz.py ====
assert abs(P.ZUG - .60) < 1e-6
HIN = ((.235, .264), (.770, .263), (1.304, .268), (1.840, .262), (2.362, .271)); HER = ((.499, .271), (1.033, .271), (1.572, .268), (2.102, .260), (2.633, .251))      # einzelne Züge in saege_c, von Pegeltal zu Pegeltal
HOHL = ((.995, .33), (2.318, .33))                          # zwei Züge in saege_a mit dem hohlen Ton des Holzes
def zug(t, i, db, hohl=-5.):
    hin = i % 2 == 0; a, d = (HIN if hin else HER)[(i // 2) % 5]; add('saege_c', t, db if hin else db - 1.5, a, d, .012, .025, d / .287, p=-.12 if hin else .12)
    if hin: a, d = HOHL[(i // 2) % 2]; add('saege_a', t - .01, db + hohl, a, d, .02, .06, d / .30, h=180)
for i in range(2): zug(.30 * i, i, (-4.0, -2.0)[i], -2.)
PLAN.append((0., 'saege_c + saege_a', -4., 'die letzten zwei Sägezüge (0,00 und 0,30 s)'))
K = int((L - P.SAEGE) / .3 + 1e-6); auf = lambda t: np.interp(t, (P.SAEGE, 52.9, 53.9, 54.2, 55.5), (-13, -8.5, -9.5, -13, -26)); an = lambda t: np.interp(t, (67.5, 68.4, 69.3, L), (-26, -16, -12, -10))
for k in range(K, 0, -1):
    t = L - .3 * k
    if t < 55.35: zug(t, k, auf(t))
    elif t > 67.45: zug(t, k, an(t))
PLAN += [(P.SAEGE, 'saege_c + saege_a', -8.5, 'Säge am Bremer Sessel, blendet bis 55,5 s aus'), (67.5, 'saege_c + saege_a', -10., 'Säge kommt zurück und steigt bis über die Naht an')]

# ==== Einstieg: Bein bricht, Sessel schlägt auf, schaukelt nach, Kamera fährt auf ====
t = P.KRACH; u = P.STOSS[0]
add('krach', t - .012, 2., 0., .27, .001, .17, 1.06, was='Bein bricht: trockener Holzkrach'); add('bruch', t - .004, -1., 0., .40, .001, .15, 1.0, p=.15, was='… dazu helles Splittern'); add('kiste', t + .055, -8, 0., .60, .002, .25, .92, p=-.25, was='… Fasern reißen nach')
add('boom', t, 1.5, 0., .75, .002, .45, 1.15, f=260, tief=True, was='… tiefer Schlag')
add('einsturz', u - .08, -5., .16, .95, .05, .55, 1., was='Sessel schlägt auf, Holz poltert'); add('holzfall', u - .008, .0, 1.729, .34, .002, .18, .80, was='… harter Aufprall'); add('boom', u, 2.5, 0., 1.1, .002, .70, .82, f=220, tief=True, was='… tiefer Schlag')
for v, a, g, r, p in zip(P.STOSS[1:], (3.660, 1.999, 6.008), (-5., -9., -13.5), (.92, 1.0, 1.06), (.25, -.25, .25)): add('holzfall', v - .008, g, a, .24, .002, .12, r, p=p, was='Sessel springt nach und schlägt wieder auf')
add('stuhl_knarzt', P.STOSS[1] + .08, -13, 2.05, .62, .06, .15, .95, was='leises Knarzen beim Schaukeln')
whoosh(2.25, -8.5, 1.65, 'Kamera fährt auf (1,6 bis 3,2 s)'); whoosh(2.55, -13, .95, '… zweiter, hellerer Schwung')

# ==== Fahrten zu den Ländern, Säulen, Reaktion des Sessels ====
SAEULE = {k: (.43, .65) if k != 'HB' else (.41, .755) for k in P.LAND}                                           # nach so vielen Sekunden schlägt die linke, dann die rechte Säule oben an (hub() in sz.py)
for i, k in enumerate(P.REIHE):
    whoosh(P.LAND[k] - (.65 if k != 'HB' else .88), -17, 1.15 if k != 'HB' else 1.4, f'Fahrt zu {P.NAME[k]}')
    v = P.WERT[k][0]; s1, s2 = SAEULE[k]; add('holzfall', v + s1 - .006, -17, 6.008, .11, .002, .07, 2.0, p=.15); add('holzfall', v + s2 - .006, -13.5, (3.895, 1.999, .286, 3.895, 1.999)[i], .13, .002, .07, 1.75, p=.25, was=f'Säulen {k} haben ihre Höhe (leiser Vorschlag {s2 - s1:.2f} s davor)'.replace('.', ','))
w = {k: P.WERT[k][1] for k in P.REIHE}
add('holzfall', w['SH'] - .008, -5., 5.780, .32, .002, .16, .72, f=2600, was='SH: Sessel steht, fester dumpfer Tritt'); add('boom', w['SH'], -6., 0., .5, .002, .3, 1.3, f=240, tief=True)
add('stuhl_knarzt', w['NW'] - .02, -9., 5.38, .55, .02, .15, 1.0, was='NW: kurzes Knarzen')
add('diele', w['SL'] - .02, -8., .64, .44, .03, .14, .90, p=-.1, was='SL: Knarzen'); add('stuhl_knarzt', w['SL'] + .42, -12, 13.90, .55, .05, .18, .95, p=.1)
for v, g, a, r, p in ((-.04, -6., 3.660, .95, -.3), (.27, -9., 1.999, .90, .3)): add('holzfall', w['NI'] + v - .008, g, a, .24, .002, .12, r, p=p, was='NI: Sessel wackelt')
add('stuhl_knarzt', w['NI'] + .08, -15, 3.10, .60, .05, .18, 1.05)
v = w['HB']; add('krach', v - .05, -6., .0, .20, .001, .12, 1.22, p=-.1, was='HB: kräftiges Knacken im Bein'); add('bruch', v - .04, -8., 0., .25, .001, .12, 1.1, p=.1); add('diele', v + .47, -10., 1.75, .72, .02, .22, .82, was='HB: Bein ächzt'); add('boom', v - .04, -7., 0., .5, .002, .3, 1.2, f=240, tief=True)

# ==== Saarland: ein zweiter Sessel rückt heran ====
add('stuhl_schieben', P.PARTNER - .10, -9., 0., .98, .01, .2, 1.0, p=.35, f=4200, was='grauer Sessel wird herangeschoben'); add('holzfall', P.PARTNER + .95, -13, 5.780, .22, .002, .12, 1.0, p=.2, f=3000, was='… steht')

# ==== Bundesrat: 22 Steine, Geldbündel, Stempel ====
whoosh(P.GELD + .58, -17, 1.4, 'Fahrt zum Bundesrat'); m_ = re.search(r'^TAKT, FLUG = ([\d.]+), ([\d.]+)', open(f'{D}/blender/rat.py', encoding='utf-8').read() if os.path.exists(f'{D}/blender/rat.py') else '', re.M); TAKT, FLUG = (float(m_[1]), float(m_[2])) if m_ else (.040, 1.06)      # Takt und Flugzeit der Kugeln
ST = P.RAT + FLUG + TAKT * np.arange(22); zz = np.random.default_rng(27)
HZ = ((3.895, 2.1), (1.999, 1.9), (.286, 2.0), (6.008, 1.6), (4.258, 1.7))
for i, v in enumerate(ST): a, r = HZ[(i * 2) % 5]; add('holzfall', v - .004, -19.5 + 1.2 * zz.normal(), a, .13, .002, .08, r * (1 + .03 * zz.normal()), p=-.5 + i / 21, f=3200)
PLAN.append((ST[0], 'holzfall', -19.5, f'22 Kugeln landen nacheinander, von links nach rechts, bis {ST[-1]:.2f} s'.replace('.', ',')))
add('papier', P.STOPP0, -14, .27, .62, .08, .25, .85, h=300, p=.25, was='Pult mit dem Geldbündel gleitet von rechts heran')
add('stempel', P.STOPP - .012, 1.5, .188, .55, .002, .25, .86, was='Stempel „gestoppt“'); add('holzfall', P.STOPP - .004, -4., 1.729, .28, .002, .16, .78); add('boom', P.STOPP, 1.5, 0., .9, .002, .55, 1.0, f=240, tief=True, was='… tiefer Schlag')

# ==== Frage: alle Sessel wackeln, Fahrt zurück zum Bein ====
for i, (v, g) in enumerate(((.10, -11), (.31, -14), (.45, -12), (.70, -15), (.86, -14), (1.12, -17), (1.34, -19))): a, r = ((3.660, 1.05), (1.999, 1.2), (5.780, .95), (6.008, 1.1), (.286, 1.25))[i % 5]; add('holzfall', P.FRAGE + v, g, a, .20, .002, .10, r, p=(-.6, .5, -.1, .7, -.4)[i % 5], f=4500)
PLAN.append((P.FRAGE, 'holzfall', -11., 'alle fünf Sessel wackeln, leises Klappern bis 67,1 s')); whoosh(P.FRAGE - .02, -18, 1.2, 'Kamera fährt zurück zur Karte'); whoosh(68.9, -17, 1.5, 'Kamera fährt zurück zum Bein')

# ==== Musik „Displaced“ ab Takt 24 der Aufnahme: erster Takt noch leiser (Platz für den Bruch), der Beat setzt bei 2,18 s mit der auffahrenden Kamera ein ====
mu = s('musik'); BAR = 240 / 110; i0 = round(23 * BAR * SR); X = int(.05 * SR); mus = mu[i0:i0 + N].copy(); k = np.linspace(0, np.pi / 2, X)[:, None]; mus[-X:] = mus[-X:] * np.cos(k) + mu[i0 - X:i0] * np.sin(k)      # Überblendung in den letzten 50 ms auf den Anlauf vor Takt 24

# ==== Mischung auf dem Ring (dreimal hintereinander filtern, die Mitte nehmen) ====
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)).mean(1), 4); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = mid(lp(1 - .42 * ve, 3))[:, None]; fduck = mid(lp(1 - .18 * ve, 5))[:, None]
msh = mid(T3(mus) - .6 * lp(T3(mus), 120)); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20); fxn = fx * fduck
for kind, y in (('music', vo + mus + fxn), ('fx', vo + fxn)):
    tmp = f'{TMP}/swj_{os.getpid()}_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.; ziel = f'{D}/mix_superwahljahr_{kind}.flac'
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS'
    for _ in range(5):                                      # Lautheit −14 LUFS einmessen (nur der mittlere Umlauf)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', kette() + ',ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if '-v' in sys.argv:
    sp = lambda x: rms(band(x, 300, 4000), .05)[::480]; a, f_, u = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); db = lambda x: 20 * np.log10(x / ref + 1e-6); on = a > ref * 10 ** (-20 / 20)
    for q0, q1 in ((0, 3), (0, 1), (1, 2), (2, 3), (3, 52.3), (52.3, 55.5), (55.5, 67.5), (67.5, L)): i = np.arange(len(a)); i = i[(i / 100 >= q0) & (i / 100 < q1) & on]; print(f'{q0:5.1f}–{q1:5.1f} s  Geräusche gegen Stimme im Sprachband: {10 * np.log10((f_[i] ** 2).mean() / (a[i] ** 2).mean()):6.1f} dB   Musik: {10 * np.log10((u[i] ** 2).mean() / (a[i] ** 2).mean()):6.1f} dB')
    import json; W = [(w['text'], 10 * np.log10((a[i] ** 2).mean() / (f_[i] ** 2).mean())) for w in json.load(open(f'{D}/voice/words_video.json', encoding='utf-8'))['woerter'] for i in [slice(int(w['start'] * 100), max(int(w['start'] * 100) + 1, int(w['end'] * 100)))]]
    print('Abstand Stimme zu Geräuschen je Wort, Anfang:', ', '.join(f'{w} {d:.0f}' for w, d in W[:6]), '| sonst knappste:', ', '.join(f'{w} {d:.0f}' for w, d in sorted(W[6:], key=lambda q: q[1])[:8]), '(dB)')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB'); print('Säge-Raster: erster Zug bei', round(L - .3 * K, 3), 's')
    for z in sorted(PLAN): print(f'| {z[0]:.2f} | {z[3]} | {z[1]} | {z[2]:+.1f} |')
