# Musik „Dein Führerschein verpetzt dich“: schneidet aus der Aufnahme genau ganze Takte für die Schleife (52,36 s) und mischt die Hörproben mit Tom.
#   python fuehrerschein/musik_schnitt.py [delivery|drummer|funk]      (ohne Angabe alle drei, wenige Sekunden je Stück)
# Schreibt sfx/musik_<name>.48k.wav (Schleife, 2.513.280 Samples, Beginn t = 0, ohne Stimme, nicht im Repository) und vorschau/musik_<nr>_<name>.mp3 (erste 16 s mit Stimme, −14 LUFS).
# Takte zählen ab 0 der Aufnahme, „eins“ = Zeit der Eins von Takt 0. Jede Zeile in PLAN: (Takt der Aufnahme, Pegel in dB). Nur gemessen, niemand hat die Stücke angehört. Begründung: musik.md
import os, sys, json, subprocess, numpy as np
from math import gcd
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = 2618 * SR // 50; L = N / SR
STUECKE = {
 'delivery': dict(nr=1, titel='Special Delivery', kuenstler='The New Fools', id='a597d05a-ca5b-390a-bd1b-6097c2e3988c', datei='ES_Special Delivery - The New Fools.wav', bpm=115., eins=.131,
   plan=[(52, 0), (53, 0), (54, 0), (55, 0),                       #  0,00 s Hook und „Steht da eine Fünf“: dichtester Teil, beginnt auf einem Becken
         (12, 0), (13, 0),                                          #  8,38 s „Verloren, geklaut oder umgetauscht“: Gitarre mit Wah
         (27, 0), (28, 0), (29, 0), (30, 0), (31, 0), (32, 0), (33, 0),      # 12,57 s „Und kennst du auch …“: Schlagzeug setzt für zwei Schläge aus, dann schlanke Strophe unter Nummer zwei; ab 23,04 s fast nur Bass und Snare, Platz für Kalenderblatt und Stempel
         (36, 0), (37, 0), (38, 0), (39, 0),                        # 27,23 s „dreh ihn um“: offene Becken kommen dazu, Brille und 25 Euro
         (44, 0), (45, 0), (46, 0),                                 # 35,60 s 78 und 171: voller
         (59, 0), (60, -3),                                         # 41,89 s „Aber nur ohne Fahrgäste“: Trommelstöße mit Löchern, letzter Schlag auf 43,98 s, dann klingt alles aus: „Und die Hundertvierundsiebzig?“
         (23, -2),                                                  # 46,08 s „Die verrate ich dir nicht“: eine Fläche, ab dem dritten Schlag ein Trommelwirbel
         (50, 0), (51, 0)],                                         # 48,17 s „Schreib es in die Kommentare“: alles wieder da, 51 läuft ungeschnitten über die Naht in 52
   nachklang={22: 1.1}),
 'drummer': dict(nr=2, titel="Drummer's Game 1", kuenstler='August Wilhelmsson', id='309b577d-165f-3a6b-a50a-d1a80928c633', datei="ES_Drummer's Game 1 - August Wilhelmsson.wav", bpm=120.005, eins=.006,
   plan=[(46, 0), (47, 0), (48, 0), (49, 0), (50, 0), (51, 0), (52, 0), (53, 0),      #  0,00 s Hook bis zum Übergang: voller Teil
         (8, 0), (9, 0), (10, 0), (11, 0),                          # 16,11 s Nummer zwei: nur Schlagzeug, Bass und einzelne Einwürfe
         (12, 0), (13, 0),                                          # 24,17 s Stempel
         (16, 0), (17, 0), (18, 0), (19, 0),                        # 28,19 s Brille und 25 Euro
         (38, 0), (39, 0), (40, 0), (41, 0),                        # 36,25 s 78 und 171
         (42, 0), (43, 0),                                          # 44,31 s „Und die Hundertvierundsiebzig?“: nur ein Ton und tiefe Schläge wie ein Herz
         (44, 0), (45, 0)],                                         # 48,33 s „Kommentare“: alles wieder da, läuft ungeschnitten über die Naht
   nachklang={}),
 'funk': dict(nr=3, titel="Don't Funk with Me", kuenstler='Daniel Fridell', id='29f46264-0ebf-4a99-b792-c05e10969712', datei="ES_Don't Funk with Me - Daniel Fridell.wav", bpm=96.995, eins=1.041,
   plan=[(16, 0), (17, 0), (18, 0), (19, 0), (20, 0), (21, 0), (22, 0), (23, 0),      #  0,00 s Hook, Zählreihe, Nummer zwei
         (34, 0), (35, 0), (36, 0), (37, 0), (38, 0), (39, 0), (40, 0), (41, 0), (42, 0),      # 19,95 s Jahreszahlen bis Bus
         (49, 0),                                                   # 42,39 s „Aber nur ohne Fahrgäste“: bleibt stehen, Trommelwirbel
         (4, 0),                                                    # 44,88 s „Hundertvierundsiebzig?“: nur noch der Bass
         (7, 0), (15, 0)],                                          # 47,37 s Anlauf, 15 läuft ungeschnitten über die Naht in 16
   nachklang={}),
}
lies = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
flt = lambda x, f, art, n=2: sosfiltfilt(butter(n, f, art, fs=SR, output='sos'), x, axis=0); lin = lambda d: 10 ** (np.asarray(d) / 20); dB = lambda v: 20 * np.log10(np.maximum(v, 1e-9))
def takte(st):
    """Aufnahme auf genaues Maß ziehen: ein Takt = N / Zahl der Takte"""
    n = len(st['plan']); tk = N / n; q = 240 / st['bpm'] * SR; r = tk / q; x = lies(f"{D}/sfx/{st['datei']}"); y = resample(np.pad(x, ((SR, SR), (0, 0))), round((len(x) + 2 * SR) * r), axis=0); null = (st['eins'] * SR + SR) * r; return y, null, tk, n, (r - 1) * 100
def ausgleich(y, null, tk, plan):
    """Pegel je Takt über 250 Hz: gleicht Unterschiede zur Hälfte aus, damit laute Teile nicht schreien und schlanke nicht verschwinden; Atempausen bleiben leise"""
    h = (flt(y, 250, 'high') ** 2).mean(1); p = np.array([10 * np.log10(h[int(null + t * tk):int(null + (t + 1) * tk)].mean() + 1e-12) for t, _ in plan]); m = np.median(p); return np.clip(-.5 * (p - m), -2.5, 2.5) * (p > m - 6), p - m
def schnitt(st, X=.030, VOR=.003):
    y, null, tk, n, z = takte(st); aus, roh = ausgleich(y, null, tk, st['plan']); buf = np.zeros((N + SR, 2)); pl = st['plan']; st['schnitte'] = []
    hol = lambda a, b: y[max(0, a):b] if a >= 0 else np.pad(y[:b], ((-a, 0), (0, 0)))
    for i, (t, g) in enumerate(pl):
        vor, nach = pl[i - 1][0], pl[(i + 1) % n][0]; a, b = round(i * tk), round((i + 1) * tk); s = round(null + t * tk); w = b - a; xi, vo = int(X * SR), int(VOR * SR); G = lin(aus[i] + g)
        if vor != t - 1: st['schnitte'].append((i, round(a / SR, 2), vor, t))
        kopf = xi + vo if vor != t - 1 else 240; x = hol(s - kopf, s + w).copy(); f = np.ones(len(x)); r = xi if vor != t - 1 else 240; f[:r] = np.sin(np.linspace(0, np.pi / 2, r)) if vor != t - 1 else np.linspace(0, 1, r)          # am Schnitt gleich laut, im Lauf gerade überblendet
        if nach != t + 1: f[-(xi + vo):-vo] *= np.cos(np.linspace(0, np.pi / 2, xi)); f[-vo:] = 0
        else: f[-240:] *= np.linspace(1, 0, 240)
        x = x * f[:, None] * G; j = (a - kopf + np.arange(len(x))) % N; np.add.at(buf, j, x)
        if (i + 1) in st['nachklang']: d = int(st['nachklang'][i + 1] * SR); q = hol(s + w - xi - vo, s + w + d) * G; e = np.ones(len(q)); e[:xi] = np.sin(np.linspace(0, np.pi / 2, xi)); e[-d:] *= np.cos(np.linspace(0, np.pi / 2, d)) ** 2; np.add.at(buf, (b - xi - vo + np.arange(len(q))) % N, q * e[:, None])
    return buf[:N], z, aus, roh, tk
def stimme():
    v = lies(f'{D}/voice/stimme.flac'); v = np.pad(v, ((0, max(0, N - len(v))), (0, 0)))[:N]; v = flt(v, 65, 'high'); v = v - .16 * flt(v, (180, 380), 'band') + .13 * flt(v, (2600, 5200), 'band'); return v * .9 / np.abs(v).max()
def mischen(mus, v, unter=20., tief=-8., weichen=5., mitten=-4.):
    """Musik unter Tom: Tiefbass abgesenkt, Platz bei 700 bis 3200 Hz, sanftes Ausweichen; im Sprachband „unter“ dB unter der Stimme, solange er spricht"""
    m = mus - (1 - lin(tief)) * flt(mus, 110, 'low'); m = m - (1 - lin(mitten)) * flt(m, (700, 3200), 'band'); e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(7200) / 7200, 'same')); sp = np.clip((dB(e) - dB(e.max()) + 34) / 12, 0, 1); k = int(.16 * SR); sp = np.convolve(np.r_[sp[-k:], sp, sp[:k]], np.hanning(k) / np.hanning(k).sum(), 'same')[k:-k]; m = m * lin(-weichen * sp)[:, None]
    A, B = flt(v, (500, 4000), 'band'), flt(m, (500, 4000), 'band'); t = sp > .8; g = np.sqrt((A[t] ** 2).mean() / (B[t] ** 2).mean()) * lin(-unter); return m * g, sp
def laut(wav, ziel, von=0., d=None):
    """zwei Durchgänge loudnorm auf −14 LUFS"""
    vor = 'acompressor=threshold=-18dB:ratio=1.8:attack=12:release=180:makeup=1,alimiter=limit=0.84:level=false'; r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', vor + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='ignore').stderr; m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', vor + f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', str(SR), '-b:a', '256k', ziel], check=True)
if __name__ == '__main__':
    v = stimme(); os.makedirs(f'{D}/vorschau', exist_ok=True)
    for k in [a for a in sys.argv[1:] if a in STUECKE] or STUECKE:
        st = STUECKE[k]; mus, z, aus, roh, tk = schnitt(st); mus = mus * .7 / np.abs(mus).max(); wavfile.write(f'{D}/sfx/musik_{k}.48k.wav', SR, (mus * 32767).round().astype(np.int16)); m, sp = mischen(mus, v)
        A, B, C = (flt(q, (500, 4000), 'band') for q in (v, m, mus)); w = json.load(open(f'{D}/voice/worte.json', encoding='utf-8')); T = np.zeros(N, bool); [T.__setitem__(slice(int(q['a'] * SR), int(q['b'] * SR)), True) for q in w]
        print(f"\n{st['titel']}: {len(st['plan'])} Takte zu {tk / SR:.4f} s, Dehnung {z:+.2f} %, Schnitte {[(s[1], s[2], s[3]) for s in st['schnitte']]}"); print('  Ausgleich', ' '.join(f'{a:+.1f}' for a in aus)); print(f"  Abstand im Sprachband: gesamt {dB(np.sqrt((A[T] ** 2).mean() / (B[T] ** 2).mean())):.1f} dB, erste 16 s {dB(np.sqrt((A[:16 * SR][T[:16 * SR]] ** 2).mean() / (B[:16 * SR][T[:16 * SR]] ** 2).mean())):.1f} dB, in den Pausen {dB(np.sqrt((A[T] ** 2).mean() / (B[~T] ** 2).mean())):.1f} dB; Naht Sprung {np.abs(mus[0] - mus[-1]).max():.4f}, üblicher Schritt {np.percentile(np.abs(np.diff(mus[:SR], axis=0)), 99):.4f}")
        q = (v + m)[:16 * SR].copy(); q[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None] ** 1.5; tmp = f'{D}/vorschau/_{k}.wav'; wavfile.write(tmp, SR, (q * .8 / max(.8, np.abs(q).max())).astype(np.float32)); laut(tmp, f"{D}/vorschau/musik_{st['nr']}_{k}.mp3"); os.remove(tmp)
