# Ton „Deutschland ohne Steuern“ als nahtlose Schleife in Stereo (31 Takte bei 110 BPM = zeit.L = 67,636 s):
#   python audio_ohnesteuern.py [-v]       → mix_ohnesteuern_music.flac (mit Musik) und mix_ohnesteuern_nomusic.flac (nur Stimme und Geräusche); -v druckt Prüfwerte und Ablaufplan
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Satzzeiten und Ereignisse kommen aus blender/zeit.py, die Aufschläge aus den gerechneten Lagen der Einstürze
# (pc-out/ohnesteuern/lagen_g_*.npz; fehlen sie, aus aufschlaege.json). Verschiebt sich etwas, wandert der Ton von selbst mit. Quellen und Ablauf: SOUNDS.md.
import sys, os, re, json, math, glob, hashlib, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); BL = f'{D}/blender'; LAGER = f'{R}/pc-out/ohnesteuern'; sys.dont_write_bytecode = True; sys.path.insert(0, BL); import zeit as Z, kamera
SR = 48000; N = round(Z.L * SR); L = N / SR; TMP = tempfile.gettempdir(); fx = np.zeros((N, 2)); amb = np.zeros((N, 2)); PLAN = []; SITZ = []; B, E = Z.B, Z.E; SCH = '-v' in sys.argv
Q = {os.path.basename(f)[:-8]: f for f in glob.glob(f'{D}/sfx/*.48k.wav')}

# ==== Zeiten: Einstürze aus der Physik, Bausteine aus ihren Modulen (gelesen, nicht geladen, weil bpy fehlt) ====
PLATZ = dict(theater=(0, 0), feuerwehr=(0, 32), krankenhaus=(0, 64), schule=(36, 64), polizei=(36, 32), rathaus=(36, 0), kasse=(18, -25.5), strasse=(18, 54.7))
def stoesse(x):
    """je Bild: Summe der Quadrate aller plötzlichen Abbremsungen (E, Aufschläge) und Summe der Geschwindigkeiten (W, was gerade in Bewegung ist)"""
    v = np.linalg.norm(np.diff(x[:, :, :3].astype(float), axis=0), axis=2) * 50; v = v[:, v.max(0) < 40]; d = np.clip(v[:-1] - v[1:], 0, None); return np.concatenate([[0], (np.where(d > 1, d, 0) ** 2).sum(1), [0]]), np.concatenate([[0], np.where(v > .3, v, 0).sum(1)])
def physik():
    f = f'{D}/aufschlaege.json'; alt = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; neu = dict(alt)
    for g in Z.KARTE:
        h = hashlib.md5(b''.join(open(f'{BL}/{q}', 'rb').read() for q in ('stk.py', 'netzbau.py', f'g_{g}.py'))).hexdigest()[:10]; p = f'{LAGER}/lagen_g_{g}_{h}.npz'
        if alt.get(g, {}).get('abdruck') == h: continue
        if not os.path.exists(p): print('ACHTUNG: keine Lagen für', g, h, '– nehme', alt.get(g, {}).get('abdruck')); continue
        e, w = stoesse(np.load(p)['x']); neu[g] = dict(abdruck=h, E=[round(float(q), 1) for q in e], W=[round(float(q), 1) for q in w])
    p = max(glob.glob(f'{LAGER}/lagen_strasse_*.npz'), key=os.path.getmtime, default=None); h = p and os.path.basename(p)[14:-4]          # der Abdruck der Straße lässt sich nur in Blender rechnen: neueste Datei
    if p and alt.get('strasse', {}).get('abdruck') != h: e, w = stoesse(np.load(p)['x']); neu['strasse'] = dict(abdruck=h, E=[round(float(q), 2) for q in e], W=[round(float(q), 1) for q in w])
    if neu != alt: json.dump(neu, open(f, 'w', encoding='utf-8'))
    return neu
class _Theater(type(Z.KARTE['theater'])):      # stadt.py schiebt nach 2,5 s Einsturz 1,2 s ein (Fassade kommt zur Ruhe); hier zählen weiter die Sekunden der Physik
    def __init__(s, k): super().__init__(k.P, k.z)
    def geburt(s, tau): return super().geburt(tau + 1.2 if tau > 2.5 else tau)
    def __call__(s, t): v = super().__call__(t); return v if v <= 2.5 else max(2.5, v - 1.2)
PH = physik(); KA = dict(Z.KARTE, theater=_Theater(Z.KARTE['theater']), strasse=Z.Karte([(Z.STRASSE, 0.), (Z.STRASSE + 4.58, 4.58)], Z.STRASSE_ZUR))
def schlag(g, tau, nah=.07):
    """Videozeit des stärksten Aufschlags von Haus g im Umkreis der Einsturzsekunde tau"""
    e = np.array(PH[g]['E']); a, b = max(0, round((tau - nah) * 50)), round((tau + nah) * 50) + 1; return KA[g].geburt((a + int(np.argmax(e[a:b]))) / 50)
def zurueck(g, tau):
    """Videozeit, zu der der Rückwärtslauf die Einsturzsekunde tau noch einmal durchläuft"""
    a, b = KA[g].z; t = np.arange(a, b, .001); return float(t[np.argmin([abs(KA[g](q) - tau) for q in t])])
def aus(datei, *namen):
    """liest einfache Zeitkonstanten aus einem Blender-Modul"""
    v = {'zeit': Z, 'Z': Z, 'math': math, 'B_': B, 'E_': E}
    for z in open(f'{BL}/{datei}.py', encoding='utf-8'):
        if re.match(r'([A-Z][A-Za-z0-9_]*(?:\s*,\s*[A-Z][A-Za-z0-9_]*)*|_Q)\s*=', z):
            for q in z.split('#')[0].split(';'):
                try: exec(q.strip(), v)
                except Exception: pass
    return [v[k] for k in namen]
LT0, STRICH, ROLLT = aus('lohn', 'T0', 'STRICH', 'ROLLT'); q = LT0 + max(1.7, min(3.2, E('lohn') - LT0)); LO = Z.Karte([(LT0, 0.), (q, 2.36), (q + 5.6, 7.96)], Z._zur(1)).geburt
AN_HELL, AN_ROT, W_AN = aus('leitungen', 'AN_HELL', 'AN_ROT', 'W_AN'); KNALL = Z.ROT_AUS; LEER = E('antwort') - .2; ENDE = Z._zur(0)
def seite(g, t, z=4.):
    """Stereolage −.42 … .42 aus der Kamera (Bildrand = ±.42)"""
    ziel, az, ho, w, d = kamera.werte(t); a, e = math.radians(az), math.radians(ho); r = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); re_ = np.cross(-r, (0, 0, 1)); re_ /= np.linalg.norm(re_); q = np.array((*PLATZ[g], z)) - (np.array(ziel) + r * d); return float(np.clip(.42 * (q @ re_) / (q @ -r) * d / (w / 2), -.42, .42))

# ==== Werkzeuge ====
CA = {}
def s(k):
    if k not in CA: CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (p + 1) * np.pi / 4; return x * np.array([np.cos(w), np.sin(w)]) * 1.414       # Balance, die Breite der Aufnahme bleibt
def glatt(y, w):                                              # gleitendes Mittel über w Sekunden
    n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2 + 0, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0))
dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9))

# ==== Stimme (schon als Schleife geschnitten, Beginn bei t = 0); nur Pegel und eine leichte Entzerrung: etwas weniger Dröhnen, etwas mehr Präsenz ====
vo = s(f'{D}/voice/stimme.flac').copy(); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; v3 = hp(np.concatenate([vo] * 3), 65); vo = (v3 - .16 * band(v3, 180, 380) + .13 * band(v3, 2600, 5200))[N:2 * N]; vo *= .9 / np.abs(vo).max()
VS = .055; vo = np.roll(vo, round(VS * SR), axis=0)          # Die Schnittstelle der Stimme liegt mitten im A von „Ab“ (55 von 95 ms stehen am Ende der Datei). Um 55 ms gedreht beginnt das Video mit dem ganzen Wort; Bild und Geräusche bleiben, wo sie sind. Wird die Naht einmal in voice/schnitt.py verlegt, hier 0 setzen
t = np.arange(N) / SR; vo *= 1 + .41 * np.interp(t, (E('steuer') + VS - .26, E('steuer') + VS - .20, E('steuer') + VS, E('steuer') + VS + .08), (0, 1, 1, 0))[:, None]          # „mehr“ liegt 6 dB unter den übrigen Wörtern und genau unter dem größten Aufschlag: 3 dB angehoben
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

def anschlag(x, bis=.4):
    """Beginn des Anschlags im Ausschnitt: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts der ersten 0,4 s erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
def add(k, t, db, a=0., d=.5, fi=.003, fo=.12, r=1., p=0., f=None, h=None, was=None, tief=False, zu=None, auf=False, rueck=False, satt=0., nenn=None):
    """Ausschnitt a … a + d der Aufnahme k ab t; db = lautestes 50-ms-Stück gegen die Stimme (tief: über das ganze Band statt 200–14000 Hz gemessen); r = Tonhöhe/Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf,
    auf = der Anschlag im Ausschnitt sitzt genau auf t, rueck = rückwärts (mit auf endet der Schwung genau auf t), satt = Obertöne der Tiefe für kleine Lautsprecher, nenn = Name für die Prüfung"""
    x = s(k)[int(a * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h, 4 if h and h > 150 else 2) if h else hp(x, 38 if tief else 60)
    if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
    v = anschlag(x) if auf else 0.
    if v > .015: x = x[int((v - .015) * SR):]; v = .015       # was die Aufnahme vor dem Anschlag enthält, fällt weg
    if rueck: x = x[::-1]; v = len(x) / SR - v if auf else 0.
    x = fade(pan(x, p), fi, fo)
    if zu: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
    pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * VREF * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); ring(fx, x, t - v)
    if was: PLAN.append((t % L, k, db, was))
    if nenn: SITZ.append((t % L, nenn))
def bett(g, k, a, d, db, von, bis, hoch=.36, ab=.22, r=1., f=None, h=None, art='E', rueck=False, was=None, voll=0.):
    """durchlaufendes Trümmergeräusch, dessen Lautstärke aus der Physik kommt: Die Aufnahme wird geebnet und mit den Aufschlägen (E) oder der Bewegung (W) des Hauses g zur Videozeit gesteuert.
    hoch = Exponent (klein = gleichmäßiger), ab = Ausklang je Aufschlag, voll = Grundpegel, rueck = umgedrehtes Material im Rückwärtslauf"""
    n = int((bis - von) * SR); t = von + np.arange(0, n, 48) / SR; tau = np.array([KA[g](q) for q in t]); e = np.array(PH[g][art]); c = np.interp(tau * 50, np.arange(len(e)), e) * np.abs(np.gradient(tau, t)); y = 0.; o = np.zeros(len(c)); q = math.exp(-.001 / ab)
    for i in (range(len(c)) if not rueck else range(len(c) - 1, -1, -1)): y = max(c[i], y * q); o[i] = y
    o = np.maximum((o / (o.max() + 1e-9)) ** hoch, voll); o = np.interp(np.arange(n) / 48, np.arange(len(o)), o)
    x = s(k)[int(a * SR):int((a + d) * SR)]; x = x[::-1] if rueck else x; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); m = np.sqrt(lp((x ** 2).mean(1), 2.5).clip(1e-9)); x = x / (m + .08 * m.max())[:, None] ** .75; X = int(.08 * SR); b = np.linspace(0, 1, X)[:, None] ** .5
    while len(x) < n: x = np.concatenate([x[:-X], x[-X:] * b[::-1] + x[:X] * b, x[X:]])
    x = x[:n]; x = lp(x, f) if f else x; x = hp(x, h or 60) * o[:, None]; w = (np.interp(np.arange(n), np.linspace(0, n, 12), [seite(g, q) for q in np.linspace(von, bis, 12)]) + 1) * np.pi / 4; x = fade(x * np.stack([np.cos(w), np.sin(w)], 1) * 1.414, .02, .25)
    x *= VREF * 10 ** (db / 20) / (rms(band(x, 200, 14000), .05).max() + 1e-9); ring(fx, x, von)
    if was: PLAN.append((von % L, k, db, was))
def sinken(k, t, a, d, db, r0, r1, p=0., f=None, h=None, was=None):
    """Bandlauf: Die Tonhöhe gleitet von r0 nach r1 (Netzbrummen sackt ab oder läuft hoch)"""
    n = int(d * SR); u = np.linspace(0, 1, n); w = np.cumsum(r0 + (r1 - r0) * u ** .7) + a * SR; q = s(k); x = np.stack([np.interp(w, np.arange(len(q)), q[:, c]) for c in (0, 1)], 1); x = lp(x, f) if f else x; x = hp(x, h) if h else x
    x = pan(x * (np.sin(np.pi * u ** (.35 if r1 < r0 else 1.6)) ** .8)[:, None], p); x *= VREF * 10 ** (db / 20) / (rms(band(x, 100, 8000), .05).max() + 1e-9); ring(fx, x, t)
    if was: PLAN.append((t % L, k, db, was))
class Gruppe:
    """alle Geräusche eines Ereignisses zusammen auf einen Höchstpegel gegen die Stimme bringen (lautestes 50-ms-Stück im Fenster)"""
    def __init__(g, name, soll, von, bis): g.n, g.soll, g.w = name, soll, (von, bis)
    def __enter__(g):
        global fx; g.alt = fx; fx = np.zeros((N, 2)); return g
    def __exit__(g, *a):
        global fx
        i = np.arange(int(g.w[0] * SR), int(g.w[1] * SR)) % N; k = VREF * 10 ** (g.soll / 20) / rms(band(fx[i], 200, 14000), .05).max(); fx = g.alt + fx * k; GR.append((g.w[0] % L, g.n, g.soll, dB(k)))
GR = []
def rest(k, t, db, a, d, p=0., r=1., h=None, was=None): add(k, t, db, a, d, .06, d * .6, r, p, h=h, was=was)       # Staub und Bröckchen, die nachrieseln
def whoosh(mitte, db, dauer, was): r = .85 / dauer; add('whoosh', mitte - .293 / r, db, 0., .85, .02, .10, r, f=2600, h=150, was=was)
def reihe(g, X, nah=.07, p=None):
    """einzelne Aufschläge: (Einsturzsekunde, Aufnahme, Beginn, Dauer, Pegel, Tonhöhe, Text) auf dem stärksten Stoß der Physik"""
    for tau, k, a, d, db, r, w in X: t = schlag(g, tau, nah); add(k, t, db, a, d, .002, d * .55, r, seite(g, t) if p is None else p, auf=True, satt=.6 if k in ('abriss', 'blockasphalt') else 0., tief=k == 'blockasphalt', was=w, nenn=w)

# ==== Einstieg: Die Schleife schließt sich mit einem tiefen Schlag, die Schelle springt ab, das Rot erlischt, die Säulenfront kippt und schlägt auf ====
t0 = schlag('theater', 1.88); los = KA['theater'].geburt(.15); n = t0 - los; pt = seite('theater', t0); pk = seite('kasse', KNALL)
with Gruppe('Schlag auf der Naht', -4.5, 0., .5): add('blockasphalt', 0., -3., 3.55, 1.3, .002, .9, .9, 0., f=420, satt=.7, auf=True, was='Naht: Der Rückwärtslauf landet, tiefer weicher Schlag', nenn='Schlag auf der Naht')
add('muenzglasroll2', 0., -21., 5.3, KNALL + .30, .02, .25, .8, pk, h=900, was='Münzen laufen durch das Schauglas, bis die Schelle abspringt')
with Gruppe('Schelle springt ab', -1., KNALL - .02, KNALL + .35):
    add('riegel', KNALL, -3., 5.58, .55, .002, .35, .86, pk, auf=True, satt=.5, was='Schelle springt ab: harter Metallknall', nenn='Schelle springt ab'); add('stahlgross', KNALL, -4., 0., .9, .002, .7, 1.25, pk, auf=True, satt=.4)
add('muenzhand1', KNALL + .05, -7., 0., 1., .01, .65, .74, pk, was='Münzschwall schießt aus dem Rohr, nach rechts aus dem Bild'); add('muenzhand2', KNALL + .11, -8., 0., 1., .01, .7, .62, pk)
add('spotaus', KNALL + .02, -8., 4.80, 1.6, .01, 1.2, .72, 0., f=1800, auf=True, satt=.4, was='Das Rot erlischt: schwerer Schalter fällt'); sinken('neonaus', KNALL + .02, .32, 1.9, -9., 1.15, .28, 0., f=2400, was='… Netzbrummen sackt ab')
with Gruppe('Säulenfront schlägt auf', 2., t0 - .05, t0 + .75):
    add('blockbruch', los, -9., 4.05, .75, .002, .5, .92, pt, auf=True, was='Säulenfront reißt ab: trockener Bruch', nenn='Front reißt ab'); add('bebenriss', los, -9., 0., 1.6, .002, 1.2, 1.15, pt, satt=.8, auf=True)
    add('steinschieben', los + .03, -7.5, 9.7, n + .02, .25, .03, 1., pt, zu=((0, .18), (.45 * n, .40), (n, 1.)), was='… Stein mahlt auf Stein, immer schneller'); add('ziegelrollen', los + .85, -13., 1.05, n - .85, .2, .02, .9, pt); add('whoosh', t0 - .40, -13., 0., .42, .25, .01, .75, pt, f=1500, h=170, was='… Luft wird verdrängt')
    add('abriss', t0, 0., 8.60, 3.4, .002, 1.8, .92, pt, auf=True, satt=.6, was='Säulenfront schlägt auf (größter Aufschlag des Videos)', nenn='Säulenfront schlägt auf'); add('blockasphalt', t0, 2., 3.62, 1.4, .002, 1., .80, pt, tief=True, auf=True, satt=.8); add('beben1', t0, 0., 0., 2.2, .002, 1.7, 1.12, pt, tief=True, auf=True, satt=.6); add('bloecke', t0, -5., 9., .9, .001, .5, 1., pt, auf=True)
    add('fensterglas', t0 + .03, -13., 0., 1., .002, .7, .92, pt, f=9000, was='… Glas der Türen'); add('bloecke', schlag('theater', 2.02, .05), -5., 12.33, 1.2, .002, .8, 1.05, pt, auf=True, was='… Säulentrommeln prallen nach')
rest('schutt', t0 + .15, -6.5, 5.7, 2.4, pt, .95, was='… Schutt kommt zur Ruhe'); rest('rieseln1', t0 + .9, -17., 20.6, 2.6, pt)
add('ladenglocke1', t0 + .43, -10., .96, 1.9, .01, 1.1, 1.06, seite('theater', t0 + .5), h=1200, was='Das heile Kassenhäuschen: winziges Ladenglöckchen, vom Luftzug angestoßen')

# ==== Lohnabrechnung ====
whoosh(5.85, -21, 1.5, 'Kamera taucht zur Lohnabrechnung')
add('filzstift1', LO(STRICH[0]), -12., 1.93, LO(STRICH[1]) - LO(STRICH[0]) + .06, .02, .06, .85, .05, f=7000, was='roter Strich durch die Lohnsteuer')
a, b = LO(ROLLT[0]), LO(ROLLT[1]); add('zaehler2', a, -23., 0., b - a, .10, .25, 1., .1, f=6500, h=300, zu=((0, .5), (.4 * (b - a), 1.), (b - a, .5)), was='Zählwerk rollt (sehr leise)')
for i, (q, g) in enumerate(((ROLLT[0] + .96, -17.), (ROLLT[0] + 1.17, -16.), (ROLLT[1], -11.))): add('riegel', LO(q), g, 5.60, .30, .001, .14, 1.55 - .12 * i, .1, h=250, auf=True, was='Netto-Rollen rasten ein: Hunderter, Zehner, Einer (3.796 steht)' if i == 0 else None, nenn='Einer rastet ein' if i == 2 else None)
for i, q in enumerate((.55, .78, .98)): add('muenzstapel', LO(q + .60), -17. + i, (.34, 2.85, 3.71)[i], .22, .004, .14, .72 + .07 * i, .15 + .08 * i, f=9000, auf=True, was='drei Münzsäulen setzen sich' if i == 0 else None)
add('tauben1', LO(.44), -18., .12, .9, .02, .5, 1.1, -.25, was='Tauben flattern weg')

# ==== Staatskasse: der Stand rauscht ab ====
def rauschen(a, b, db, r=.7, rueck=False, zu=None, was=None):
    n = b - a; p = seite('kasse', (a + b) / 2); zu = zu or ((0, 0), (.30 * n, .55), (.46 * n, 1.), (.62 * n, .8), (n, 0)); add('muenzglasroll2', a, db, 5.25, min(n * r, 2.9), .1, .2, r, p, h=250, zu=zu, rueck=rueck, was=was); rueck or add('muenzkasten', a, db - 7., 32., n * .8, .1, .2, .8, p, f=5000, h=160, zu=zu); add('muenzhaufen', a, db - 4., 7.15, n * .55, .1, .2, .55, p, h=900, zu=zu, rueck=rueck)
rauschen(B('kasse') - .10, E('kasse') + .4, -7., was='Münzstand der Staatskasse rauscht ab, am schnellsten bei „die Staatskasse“'); add('muenzhand2', E('kasse') + .05, -13., 0., .9, .02, .5, .58, .1, was='… Münzen rutschen nach')

# ==== Theatersaal: Kronleuchter, Dachstuhl, Kupferblech ====
t1 = KA['theater'].geburt(2.70); p = seite('theater', t1)
with Gruppe('Theatersaal bricht', -3.5, t1 - .1, E('theater') + 1.):
    bett('theater', 'steinwand1', 2.4, 9.5, -7., KA['theater'].geburt(2.56), KA['theater'].geburt(7.4), .42, .28, was='Theatersaal bricht: Schutt folgt den Aufschlägen der Physik')
    add('kristall', t1, -6., 1.98, 1.1, .002, .7, .88, p, auf=True, was='Kronleuchter schlägt auf', nenn='Kronleuchter schlägt auf'); add('ketten', t1, -8., .42, 1.3, .004, .9, .95, p, f=8000, auf=True); add('glasscherben', t1 + .02, -10., 6.70, 1., .002, .6, .85, p); add('stammfall', t1, -6., 2., .8, .002, .5, .9, p, auf=True)
    reihe('theater', ((3.00, 'holzbohle', 20.20, .45, -8., .70, 'Holzbalken brechen'), (3.82, 'stammfall', 5.27, 1.8, -4., .88, 'Balken fallen'), (3.82, 'blechklapper', 2.16, 1.3, -8., .80, '… Kupferblech scheppert'), (4.50, 'holzbohle', 11.17, .5, -7., .68, None), (4.70, 'bohlenfall', 3.62, 1.3, -6., .78, 'Dachstuhl stürzt in den Saal'), (5.24, 'blech1', .15, 1.6, -6., .85, 'große Kupfertafel'), (5.24, 'bloecke', 3.90, 1.2, -6., .95, None), (5.76, 'stammfall', 12.95, 1.4, -6., .85, None), (6.22, 'abriss', 5.22, 2., -5., 1., 'letzte Mauer des Bühnenturms')))
rest('schutt', KA['theater'].geburt(6.4), -13., 16.6, 2.6, p)

# ==== Feuerwehr: der Schlauchturm fällt in die Halle; die Pause nach „Gemeinde“ gehört dem Einsturz ====
g = 'feuerwehr'; t2 = schlag(g, 1.46); p = seite(g, t2); los = KA[g].geburt(.14); n = t2 - los; ende = E('feuer')
with Gruppe('Schlauchturm fällt in die Halle', 0., t2 - .1, ende + 1.5):
    add('ziegelwand', los, -13., .74, .75, .004, .4, .95, p, auf=True, was='Schlauchturm löst sich: Ziegel reißen'); add('steinschieben', los + .05, -11., 62.3, (n - .06) * .9, .4, .03, .9, p, zu=((0, .1), (.5 * n, .35), (n, 1.)), was='… neigt sich und mahlt')
    bett(g, 'steinwand1', 11.1, 5.4, -2., t2 - .01, ende + 1.75, .26, .45, was='Trümmer der Halle folgen der Physik, tragen die Pause nach „Gemeinde“'); bett(g, 'massivwand', 5.5, 6., -4., t2 - .01, ende + 1.75, .26, .5)
    reihe(g, ((1.46, 'abriss', 14.05, 3.4, 0., .95, 'Turm schlägt auf das Hallendach'), (1.46, 'blockasphalt', 6.50, 1.4, 1., .85, None), (1.60, 'bohlenfall', 9., 1.2, -5., .85, None), (1.78, 'abriss', .45, 3., -2., .9, 'Dach und Wände geben nach'), (2.02, 'ziegelwand', 1.50, 1.6, -5., .9, None), (2.24, 'blockbruch', 8.05, 1.5, -4., .9, 'Mauerbrocken'), (2.48, 'bloecke', 7.3, 2., -5., .9, None), (3.12, 'abriss', 19.8, 3.2, -1., .97, 'Decke bricht in der Pause durch'), (3.82, 'schwersteine', 4.25, 1.2, -5., .85, 'letzte Brocken')))
    add('fensterglas', schlag(g, 1.78) + .05, -11., .55, 1.2, .005, .8, .9, p, f=9000, was='… Hallentore: Glas')
rest('schutt', ende + 1.1, -11., 43.6, 2.2, p, was='… Schutt rieselt nach'); rest('rieseln1', ende + 1.5, -17., 33.9, 2.6, p)

# ==== Ruhige Strecke: Rettungswagen, Krankenhaus, Müllwagen (alles leise) ====
add('transporter3', Z.RTW_LOS + .15, -17.5, 20.9, 9.8, .5, 3.5, 1., 0., h=70, f=6000, satt=.5, zu=((0, .55), (2.5, 1.), (5., .7), (9.8, .35)), was='Rettungswagen rollt aus dem Staub (Dieselmotor, leise)')
add('transporter3', Z.RTW_LOS + 5.4 - 1.85, -20., 22.6, 6.2, .5, 2.2, .92, 0., h=70, f=6000, satt=.5, zu=((0, .6), (1.85, 1.), (3.2, 1.5), (6.8, 2.2)), was='… nächster Gang, am schnellsten auf der Querstraße')          # ohne ihn wäre der Wagen, dem die Kamera folgt, ab 27 s stumm
for i, q in enumerate((1.30, 2.12, B('klinik') - 2. - Z.RTW_LOS, B('klinik') - 1.4 - Z.RTW_LOS)): add('platte1', Z.RTW_LOS + q, -17. - 2 * (i % 2), .02, .25, .002, .15, .7, -.05, f=1500, auf=True, was=('… Räder rollen vom Bordstein', None, '… und am Krankenhaus über den Bordstein', None)[i])
add('spotaus', AN_HELL, -15., 9.42, 1.4, .02, 1., .95, 0., f=3000, auf=True, was='helles Netz leuchtet auf: weicher Schalter'); sinken('neonan', AN_HELL + .02, 9.6, 1.3, -20., .45, 1., 0., f=1500, was='… Summen läuft hoch')
add('muellheber', Z.MUELL_LOS - 2.6, -21., 12.6, 2.3, .3, .5, 1., -.2, f=5000, was='Müllwagen kippt die Tonne (Hydraulik)'); add('pop', Z.FOLGEN[0] + .06, -20., 0., .075, .001, .01, 1.2, .35, auf=True, was='Blase „Folgen“ erscheint (sehr leise)')
n = Z.STRASSE - Z.MUELL_LOS + .35; add('muellwagen1', Z.MUELL_LOS, -16.5, .6, n, .5, .35, 1., .05, h=80, f=5000, satt=.3, zu=((0, .5), (1.8, 1.), (3.6, .75), (n, .6)), was='Müllwagen fährt an und rollt auf die Kreuzung zu')

# ==== Kreuzung bricht weg; die Pause nach „gerettet?“ gehört dem Asphalt ====
g = 'strasse'; ts = Z.STRASSE
with Gruppe('Kreuzung bricht weg', -2., ts - .02, ts + 2.):
    add('luftbremse2', ts + .13, -11., .14, .9, .003, .6, 1., .1, auf=True, was='Müllwagen: Vollbremsung, Druckluft'); add('reifen1', ts + .15, -17., .25, .75, .05, .3, .72, .1, f=2600, was='… Reifen blockieren')
    add('blockbruch', ts + .02, -6., 11.85, 1., .002, .5, .9, 0., auf=True, satt=.5, was='Fahrbahn reißt', nenn='Fahrbahn reißt'); add('bebenriss', ts + .02, -3., 0., 2.4, .002, 1.8, 1.1, 0., auf=True, satt=.9); add('steinschieben', ts + .08, -9., 68.4, .8, .1, .05, .85, 0.)
    bett(g, 'schutt', 28.5, 6., -6., ts + .08, ts + 3.6, .30, .3, voll=.30, was='Schotter und Platten rutschen in den Schacht'); add('asphaltbloecke', ts + .42, -2., .38, 1., .002, .6, .9, 0., auf=True, was='erste Platten brechen los')
    reihe(g, ((.88, 'abriss', 5.22, 2.2, 0., .9, 'Hauptsturz: Platten schlagen am Grund auf'), (.88, 'blockasphalt', 9.50, 1.5, 1., .88, None), (1.16, 'bloecke', 12.33, 1.4, -4., .88, 'Asphalt bricht nach'), (1.34, 'blockbruch', 4.10, 1.6, -4., .92, None), (1.52, 'asphaltbloecke', 2.82, .8, -5., .9, 'schwere Platten')), .05)
add('wasserdruck', ts + .67, -10., 4.2, 4.9, .10, 2.6, .92, .1, f=9000, zu=((0, .4), (.3, 1.), (.9, .9), (1.8, .40), (4.9, .10)), was='Wasserrohr spritzt, wird schwächer')

# ==== Schule: Ziegelwand fällt nach vorn, später bricht die Mitte; die Pause nach „bezahlen“ gehört dem Dach ====
g = 'schule'; t3 = schlag(g, 1.22); t4 = schlag(g, 3.66); p = seite(g, t3); los = KA[g].geburt(.10); n = t3 - los; ende = E('schule'); bis = ende + 1.75
with Gruppe('Vorderwand der Schule', -3., t3 - .4, t3 + .6):
    add('ziegelrollen', los, -12., .30, .95, .01, .4, .85, p, was='Vorderwand löst sich'); add('steinschieben', los + .05, -12., 40.7, n - .1, .3, .05, 1., p, zu=((0, .2), (n - .1, 1.))); bett(g, 'steinwand2', 8.3, 5., -5., los, t3 + 1.6, .40, .3, was='Ziegel und Fenster fallen (Physik)')
    reihe(g, ((.98, 'ziegelwand', .74, .9, -5., .95, 'untere Reihen prallen auf'), (1.22, 'abriss', 19.8, 2.6, 0., 1., 'Vorderwand schlägt auf den Schulhof'), (1.22, 'blockasphalt', 6.5, 1.2, 0., .95, None), (1.34, 'ziegelwurf', 5.65, 1.3, -5., .95, None)), .05, p)
    add('fensterglas', t3 - .03, -7., 0., 1.7, .003, 1., .95, p, f=9500, auf=True, was='… Klassenfenster splittern'); add('glasscherben', t3 + .30, -12., 3.45, .9, .003, .6, .9, p)
rest('rieseln1', t3 + .7, -16., 14.4, 2.6, p, was='… Krümel, dann Ruhe in der Zeitlupe')
with Gruppe('Mitte der Schule bricht', -.5, t4 - .6, ende + 1.2):
    v = KA[g].geburt(2.35); bett(g, 'massivwand', 14.8, 7., -4., v, bis, .34, .35, was='Mitte bricht ein, trägt die Pause nach „bezahlen“ (Physik)'); bett(g, 'dachziegel', 13., 8., -7., v + .3, bis, .45, .25, r=.95, was='… Dachziegel')
    reihe(g, ((3.16, 'stammfall', 10.86, 1.2, -5., .85, 'Decken brechen durch'), (3.42, 'bloecke', 3.86, 1.8, -4., .92, None), (3.66, 'abriss', 8.60, 3.2, 0., .97, 'Mittelteil stürzt ein'), (3.66, 'blockasphalt', 9.5, 1.4, 1., .85, None), (3.86, 'ziegelwand', 1.50, 1.6, -5., .85, None), (4.12, 'abriss', 5.22, 2.4, -2.5, 1.05, 'Dachstuhl folgt'), (4.30, 'bohlenfall', 12.38, 1.4, -7., .85, None), (4.70, 'ziegelwurf', 11., 1.3, -4., .9, 'letzte Dachziegel')), .06)

# ==== Polizei: der Stahlmast knickt aufs Dach ====
g = 'polizei'; t5 = schlag(g, 1.22); p = seite(g, t5); los = KA[g].geburt(.10); n = t5 - los + .02
with Gruppe('Funkmast knickt', -3., t5 - .1, t5 + .9):
    add('stahlknarz', los, -9., .60, n, .25, .03, 1.1, p, satt=.4, zu=((0, .25), (.6, .6), (n, 1.)), was='Funkmast knickt ächzend'); add('stahlgross', t5, 0., 0., 2.6, .002, 1.9, .85, p, auf=True, satt=.5, was='Mast schlägt aufs Dach der Polizei', nenn='Mast schlägt aufs Dach'); add('blockasphalt', t5, -1., 6.5, 1.2, .002, .9, .9, p, tief=True, auf=True)
    add('stahlplatte', schlag(g, 1.78), -11., 6.95, .9, .002, .6, .75, p, f=6000, auf=True); add('bloecke', schlag(g, 1.62, .04), -7., 9., 1.2, .002, .7, .95, p, auf=True, was='Dachkante bricht')
    bett(g, 'steinwand2', 15., 5., -8., t5 - .05, t5 + 2.1, .40, .35, was='Front reißt auf (Physik)')

# ==== Rathaus: der Uhrturm sackt weg, das Zifferblatt fällt, die Glocke schlägt an; die Pause nach „zusammen“ gehört dem Rathaus ====
g = 'rathaus'; t6 = schlag(g, 2.18); ende = E('rathaus'); los = KA[g].geburt(.42); p = seite(g, t6)
with Gruppe('Rathaus sackt zusammen', -.5, t6 - .1, ende + 1.4):
    add('steinschieben', los, -12., 5.6, (t6 - los) * .75, .4, .05, .75, p, zu=((0, .25), (t6 - los, 1.)), was='Uhrturm sackt weg: Stein mahlt'); bett('polizei', 'steinwand2', 23.7, 5., -9., KA['polizei'].geburt(3.9), KA['polizei'].geburt(5.4), .4, .3, was='hinten links bricht die Polizei nach')
    bett(g, 'einsturz3', 19., 10., -4., KA[g].geburt(1.), ende + 1.9, .42, .30, was='Rathaus bricht, trägt die Pause nach „zusammen“ (Physik)')
    reihe(g, ((1.50, 'abriss', .45, 2., -4., .95, 'Balkon und Arkaden brechen'), (1.70, 'bloecke', 9., 1.4, -5., .9, None), (2.04, 'blockbruch', 11.85, 1.2, -5., .9, None), (2.18, 'abriss', 14.05, 3.6, 0., .88, 'Zifferblatt schlägt auf den Platz, der Turm trifft auf'), (2.18, 'blockasphalt', 3.62, 1.5, 1., .8, None), (2.18, 'stahlplatte', 15.88, .7, -12., .8, '… Zifferblatt klirrt'), (2.74, 'abriss', 19.8, 3., -4., .92, 'Glockengeschoss schlägt in der Pause auf'), (2.74, 'bloecke', 3.86, 1.2, -3., .85, None), (2.94, 'stammfall', 8.4, 1.6, -5., .85, 'Turmhelm: Balken')), .06, p)
    add('glocke1', KA[g].geburt(2.80), 2., .38, 3.4, .002, 2.6, .94, p, auf=True, was='Turmglocke schlägt beim Aufprall an', nenn='Turmglocke')
rest('schutt', ende + 1., -11., 34.4, 2.8, p, was='… Schutt kommt zur Ruhe'); rest('rieseln1', ende + 1.7, -17., 34.6, 2.8, p); whoosh(57.75, -21, 1.6, 'Kamera fährt zurück zur Staatskasse')

# ==== Staatskasse leer: letzte Münzen, eine kreiselt aus ====
a = B('antwort') + .42 * (LEER - B('antwort')); n = LEER - a; rauschen(a, LEER + .1, -11., .75, zu=((0, 0), (.25 * n, .8), (.5 * n, 1.), (.8 * n, .5), (n, .1)), was='die letzten Münzen laufen ab, das Rauschen wird dünner')
still = ENDE[0] - .17; add('muenzkreisel1', still - 2.10, -7., .40, 2.24, .45, .03, 1., seite('kasse', still - 1.), h=180, f=9000, zu=((0, 3.2), (.6, 2.6), (1.1, 1.6), (1.7, 1.), (2.2, .9)), was='letzte Münzen kreiseln aus und liegen still, bevor der Rücklauf beginnt'); add('muenzstapel', still + .05, -15., 2.80, .25, .002, .15, .8, seite('kasse', still), f=8000, auf=True)          # laut kasse.py liegen vier der sechs Münzen zwischen 62,76 und 63,09 s; ab 63,23 s läuft das Bild rückwärts

# ==== Rückwärtslauf: alles baut sich auf, der Beckenschwung mündet genau in den Anfang ====
with Gruppe('Stadt baut sich rückwärts auf', -2., ENDE[0], ENDE[1] + .7):
    for g, k, a, d, db in (('rathaus', 'einsturz3', 19., 10., -6.), ('polizei', 'steinwand2', 8.3, 5.2, -8.), ('schule', 'massivwand', 14.8, 7., -6.)): bett(g, k, a, d, db, *KA[g].z, .38, .16, rueck=True, was=f'{g.capitalize()} setzt sich zusammen (umgedrehte Trümmer, Physik rückwärts)')
    for g, tau, k, a, d, db, w in (('theater', 1.88, 'abriss', 8.65, 1.5, -3., 'Säulenfront richtet sich auf'), ('rathaus', 2.18, 'abriss', 14.1, 1.4, -4., 'Uhrturm steigt'), ('schule', 1.22, 'abriss', 19.8, 1.3, -4., 'Ziegelwand klappt zurück'), ('feuerwehr', 1.46, 'abriss', .5, 1.2, -5., 'Schlauchturm richtet sich auf'), ('polizei', 1.22, 'stahlgross', 0., 1.2, -8., 'Funkmast schnellt hoch')): t = zurueck(g, tau); add(k, t, db, a, d, .5, .01, 1.05, seite(g, t), auf=True, rueck=True, was=f'… {w}')
rauschen(ENDE[0] + .4, ENDE[1] - .15, -13., .9, True, ((0, 0), (1.1, 1.), (2.2, .5), (2.5, .2)), 'Münzen strömen zurück in den Glaszylinder')
for i, (g, tau) in enumerate((('polizei', .10), ('schule', .10))): t = zurueck(g, tau); add('ziegelfall', t, -15., (9.6, 2.13)[i], .22, .002, .15, (.9, .85)[i], seite(g, t), f=1600, auf=True, was='Mauern rasten ein' if i == 0 else None)
add('riegel', ENDE[1] - .03, -14., 5.58, .3, .002, .2, 1., seite('kasse', ENDE[1]), auf=True, was='Schelle sitzt wieder am Rohr'); sinken('neonan', AN_ROT, 1.6, W_AN, -17., .35, 1.05, 0., f=1800, was='Das Rot kehrt zurück: Summen läuft hoch'); add('muenzglasroll2', ENDE[1] + .1, -21., 6.6, L - ENDE[1] - .1, .5, .02, .8, seite('kasse', 67.), h=900)
y = s('becken1'); i = int(np.argmax(rms(y, .01))) + 240; x = fade(lp(hp(y[:i], 300), 9000), 1.2, .010); x *= VREF * 10 ** (-7.5 / 20) / rms(band(x, 200, 14000), .05).max(); ring(fx, x, L - len(x) / SR); PLAN.append((L - 2., 'becken1', -7.5, 'Beckenschwung, mündet genau in den Anfang')); x = lp(x[::-1][:int(1.1 * SR)], 7000); ring(fx, fade(x, .002, 1.05) * 10 ** (-9 / 20), 0.); PLAN.append((0., 'becken1', -16.5, '… und klingt dort vorwärts leise aus'))

# ==== leise Stadt am Morgen über die ganze Schleife (Überblendung 1,5 s) ====
q = s('stadtsummen'); a = int(20 * SR); X = int(1.5 * SR); y = q[a:a + N].copy(); k = np.linspace(0, np.pi / 2, X)[:, None]; y[-X:] = y[-X:] * np.cos(k) + q[a - X:a] * np.sin(k); y = hp(np.concatenate([y] * 3), 120)[N:2 * N]; m = rms(y, .4); y /= (m / np.median(m)).clip(.7, None)[:, None]
amb += y * VREF * 10 ** (-29 / 20) / np.median(rms(band(y, 200, 8000), .05)[::480]); PLAN.append((0., 'stadtsummen', -29., 'leise Stadt am Morgen mit Vögeln, durchgehend'))

# ==== Musik „Displaced“ ab Takt 20 der Aufnahme: Fünf ruhige Takte lassen dem Einstieg Platz, der volle Beat setzt bei 10,91 s ein („Dafür schrumpft …“), die Atempause der Musik (Takt 40) liegt auf der fallenden Schulwand (43,6–45,8 s) ====
mu = s('musik'); i0 = round(19 * 240 / 110 * SR); X = int(.05 * SR); k = np.linspace(0, np.pi / 2, X)[:, None]; mus = mu[i0:i0 + N].copy(); mus[-X:] = mus[-X:] * np.cos(k) + mu[i0 - X:i0] * np.sin(k)

# ==== Mischung auf dem Ring (dreimal hintereinander filtern, die Mitte nehmen) ====
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)).mean(1), 4); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = mid(lp(1 - .42 * ve, 3))[:, None]
SP = (500, 4000); fx = np.tanh(fx / .62) * .62; amb *= duck          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort genau so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
WO = [dict(w, a=w['a'] + VS, b=w['b'] + VS) for w in json.load(open(f'{D}/voice/worte.json', encoding='utf-8'))]; x = T3(fx); u, o = mid(lp(x, 440)), mid(hp(x, 4600)); m = fx - u - o; sb = lambda x: mid(band(T3(x), *SP)); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w['a'] for w in WO]; WB = []
for w, n in zip(WO, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w['b'] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w['b'] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht; kurze Wörter gelten mindestens 0,2 s, weil die Wortzeiten auf rund 50 ms genau sind; in den ersten 3 s zählt eine Mischung aus dem Wort selbst und dem Mittel über drei Wörter: „du“ und „mehr“ bleiben verständlich, der Knall der Schelle bleibt stehen
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); VQ = np.where(WA < 3., VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ); SOLL = np.where(WA < 1.2, 5., np.where(WA < 3., 6., 10.2)); GW = np.zeros(len(WA)); VOR = np.where(WA < 3., .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, E('steuer') + VS, E('steuer') + VS + .38, L - .3, L), (1, 1, 0, 0, 1))[:, None]
def kurve():
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang, in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VOR[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VOR[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < 280 and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 9, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
for _ in range(12):
    g = kurve(); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; y = u * q(.45 * (1 - an[:, 0])) + m * q(1.) + o * q(.60 - .3 * an[:, 0]) + amb; z = sb(y); zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0)
fxn = y
msh = mid(T3(mus) - .6 * lp(T3(mus), 120)); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20)
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/ost_{os.getpid()}_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); G = 0.; ziel = f'{D}/mix_ohnesteuern_{kind}.flac'
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS'
    for _ in range(6):                                      # Lautheit −14 LUFS einmessen (nur der mittlere Umlauf)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rms(band(T3(x), *SP), .05)[N:2 * N:480]; a, f_, u = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); breit = rms(band(fxn, 200, 8000), .05)[::480] / VREF
    fertig = {k: s(f'{D}/mix_ohnesteuern_{k}.flac') for k in ('music', 'nomusic')}; print('Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N)
    # 1. Sitz der Aufschläge: steilster Anstieg der Geräuschspur im Umkreis von 120 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(20 * SR), int(24 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); print('Sitz der Aufschläge: nächster deutlicher Pegelsprung der Geräuschspur neben dem Bild (ms), Sprung in dB je 10 ms:'); FEHL = []
    for t, w in sorted(SITZ): k = np.arange(int((t - .12) * SR), int((t + .12) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .25))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); W = [(f"{w['text']} {KL(w['a'])}", 10 * np.log10(v / fq[i].mean()), w['a']) for w, v, i in zip(WO, VQ, IX)]
    i = np.concatenate([IX[k] for k in np.where(WA < 3)[0]]); i = i[vq[i] > laut * .01]; print('Erste 3 s: Geräusche', round(float(10 * np.log10(vq[i].mean() / fq[i].mean())), 1), 'dB unter der Stimme (500–4000 Hz, nur gesprochene Stellen)'); print('Abstand Stimme zu Geräuschen je Wort (dB, 500–4000 Hz, Fenster = Wort, mindestens 0,2 s), erste 3 s:', ', '.join(f'{w} {d:.0f}' for w, d, t in W if t < 3), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in W if q[2] >= 3), key=lambda q: q[1])[:14]), '| unter 9 dB:', sum(d < 9 for _, d, t in W if t >= 3), '| unter 5 dB am Anfang:', sum(d < 5 for _, d, t in W if t < 3))
    # 3. Pausen und Verlauf
    for n, x, y in (('nach „mehr“', E('steuer'), B('frage')), ('nach „Gemeinde“', E('feuer'), B('rtw')), ('nach „gerettet?“', E('gerettet'), B('nein')), ('nach „bezahlen“', E('schule'), B('polizei')), ('nach „zusammen“', E('rathaus'), B('antwort')), ('nach „leer“', E('antwort'), B('welches'))): x, y = x + VS, y + VS; i = slice(int((x + .06) * 100), int(y * 100)); print(f'Pause {n} ({KL(x)}–{KL(y)} s): Geräusche im Mittel {dB(np.sqrt((breit[i] ** 2).mean())):.1f} dB, Spitze {dB(breit[i].max()):.1f} dB gegen das laute Zehntel der Stimme')
    print('Geräusche je Sekunde (lautestes 50-ms-Stück, dB gegen die Stimme):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB, im Mittel der Worte', round(float(GW.mean()), 1), 'dB')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; im Sprachband während der Sprache', round(10 * np.log10((u[a > ref * .1] ** 2).mean() / (a[a > ref * .1] ** 2).mean()), 1), 'dB')
    v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette hebt laute Stellen um {np.percentile(q[on], 50):.1f} dB; stärkste Absenkung dagegen {np.percentile(q[on], 50) - q[on].min():.1f} dB bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte der Umgebung
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s: Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}'); y = hp(np.concatenate([x[-9600:], x[:9600]]), 9000); y = rms(y, .002); print(f'  Knacken? Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    print('Gruppen:', '; '.join(f'{KL(t)} {n} {q:+.1f} (Korrektur {k:+.1f})' for t, n, q, k in sorted(GR))); [print(f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |'.replace('.0 |', ' |')) for z in sorted(PLAN)]
    np.savez(f'{TMP}/ost_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), g=np.interp(np.arange(N), np.arange(len(g)) * 48, 10 ** (g / 20)).astype(np.float32))
