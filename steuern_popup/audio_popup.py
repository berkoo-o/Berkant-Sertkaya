# Ton „Deutschland ohne Steuern“ als Pop-up-Buch: nahtlose Schleife in Stereo (31 Takte bei 110 BPM = 67,636 s)
#   python audio_popup.py [-v] [--ereignisse datei.json]   → mix_popup_music.flac (mit Musik) und mix_popup_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Die Bewegungen kommen zur Laufzeit aus ereignisse.json (node ereignisse.mjs), das Umblättern aus src/buch.js, die Sätze aus src/zeit.js.
# Verschiebt sich etwas, wandert der Ton mit; unbekannte Arten werden zu leisem Rascheln, unbrauchbare Einträge übersprungen. Stimme, Musik, Ausweichen und Lautheit wie in ../ohnesteuern/audio_ohnesteuern.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); ALT = f'{os.path.dirname(D)}/ohnesteuern'; TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'
Q = {os.path.basename(f)[:-8]: f for o in (ALT, D) for f in glob.glob(f'{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor

# ==== Zeiten ====
_z, _b = (open(f'{D}/src/{n}.js', encoding='utf-8').read() for n in ('zeit', 'buch'))
SATZ = {k: (float(a), float(b)) for k, a, b in re.findall(r'(\w+): \[([\d.]+), ([\d.]+)\]', re.search(r'SATZ = \{(.*?)\};', _z, re.S)[1])}; B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]
def js(text, name): return eval(re.search(rf'export const {name} = (\[.*?\]);', text, re.S)[1], {'B': B, 'E': E})
SR = 48000; N = round(31 * 240 / 110 * SR); L = N / SR; WENDEN = js(_b, 'WENDEN'); ZUR = js(_b, 'ZURUECK'); FOLGEN = js(_z, 'FOLGEN'); NW = len(WENDEN); zb = lambda i: ZUR[0] + (NW - 1 - i) * ZUR[2]; ZENDE = zb(0) + ZUR[1]
ARTEN = {'zug', 'zug_gross', 'klapp', 'klapp_gross', 'auf', 'auf_gross', 'muenze', 'muenzen', 'rad', 'stempel', 'riss', 'faehrt', 'bremst', 'klick', 'glocke', 'schulglocke', 'sirene_kurz', 'flattert', 'rascheln', 'kalender', 'falten', 'blaettern'}
def lesen():
    try: roh = json.load(open(EDAT, encoding='utf-8'))
    except Exception as f: print('ACHTUNG: keine lesbaren Ereignisse in', EDAT, '–', f); roh = []
    out = []
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        try: bis = float(e.get('bis')); bis = bis if bis > t + .02 else None
        except (TypeError, ValueError): bis = None
        try: x = float(np.clip(float(e.get('x') or 0), -1, 1))
        except (TypeError, ValueError): x = 0.
        art, was = str(e.get('art', '')), str(e.get('was', '')); w = was.lower()
        if art not in ARTEN: print('unbekannte Art', repr(art), '→ rascheln:', was); art = 'rascheln'
        if ('kalender' in w or 'blatt' in w and 'monat' in w) and art in ('riss', 'flattert', 'rascheln', 'klapp', 'klick', 'blaettern'): art = 'kalender'          # Worte, die genauer sind als die Art
        if ('harmonika' in w or 'leporello' in w) and art in ('auf', 'auf_gross', 'rascheln', 'flattert', 'zug', 'klapp'): art = 'falten'
        if art == 'blaettern' and any(abs(t - a) < .4 for a, _ in WENDEN): continue          # große Seiten kommen aus buch.js
        out.append(dict(t=t % L, d=bis - t if bis else None, x=x, art=art, was=was, seite=e.get('seite', 0)))
    return sorted(out, key=lambda e: e['t'])
EV = lesen()

# ==== Werkzeuge ====
CA = {}
def s(k):
    if k not in CA:
        if k not in Q and not os.path.exists(k): sys.exit(f'Aufnahme fehlt: {k} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs get <ID> <ordner>)')
        CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (p + 1) * np.pi / 4; return x * np.array([np.cos(w), np.sin(w)]) * 1.414          # Balance, die Breite der Aufnahme bleibt
def glatt(y, w):                                              # gleitendes Mittel über w Sekunden
    n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9))

# ==== Stimme (schon als Schleife geschnitten); nur Pegel und eine leichte Entzerrung, 55 ms gedreht, damit das Video mit dem ganzen Wort „Ab“ beginnt, „mehr“ um 3 dB angehoben ====
vo = s(f'{ALT}/voice/stimme.flac').copy(); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; v3 = hp(np.concatenate([vo] * 3), 65); vo = (v3 - .16 * band(v3, 180, 380) + .13 * band(v3, 2600, 5200))[N:2 * N]; vo *= .9 / np.abs(vo).max()
VS = .055; vo = np.roll(vo, round(VS * SR), axis=0); t = np.arange(N) / SR; vo *= 1 + .41 * np.interp(t, (E('steuer') + VS - .26, E('steuer') + VS - .20, E('steuer') + VS, E('steuer') + VS + .08), (0, 1, 1, 0))[:, None]
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 2.5
def anschlag(x, bis=.6):
    """Beginn des Anschlags: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
class Klang:
    """Klang(t, pegel, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens tief dB lauter"""
    def __init__(k, t, pegel, was, x=0., art='', sitz=None, tief=4., nach=6.): k.t, k.p, k.was, k.x, k.art, k.sitz, k.tief = t, pegel, was, x, art, sitz, tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, rueck=False, satt=0., tief=False, p=0., vor=.02):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf, auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), rueck = rückwärts, satt = Obertöne der Tiefe für kleine Lautsprecher, p = zusätzliche Seitenlage"""
        q = s(name); x = q[int(max(0, a) * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        if rueck: x = x[::-1]; v = len(x) / SR - v if auf else 0.
        x = fade(pan(x, float(np.clip(.42 * k.x + p, -.6, .6))), fi, fo)
        if zu: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
        pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
    def __exit__(k, *a):
        global fx
        if not k.n or a[0]: return
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - VOR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(n.split('|')[0] for n in k.n)) + '`', k.p, k.was)); k.sitz is not None and SITZ.append(((k.t + k.sitz) % L, k.was))

# Vorrat je Geräusch: (Aufnahme, Beginn, Dauer); wechselt reihum, damit sich nichts hörbar wiederholt
V = {
    'seite': [('seite4', .10, 1.22), ('seite3', .08, 1.22), ('seite1', 5.0, 1.25), ('seite5', .36, 1.18), ('seite2', .70, 1.30), ('seite1', 14.50, 1.10), ('seite3', .30, 1.05), ('seite4', .22, 1.10)],
    'flap': [('seite7', .08, .50), ('seite1', 16.36, .60), ('seite13', .05, .34), ('seite9', .12, .80), ('seite11', 4.0, .42), ('seite14', .05, .40), ('seite10', .22, .62), ('seite11', 6.82, .46)],
    'luft': [('papierluft', 9.02, .34), ('papierluft', 5.66, .36), ('papierluft', 13.04, .38), ('zeitungsluft', 4.12, .38), ('papierluft', 3.23, .36), ('zeitungsluft', 2.86, .36), ('papierluft', 10.36, .36), ('zeitungsluft', 10.0, .38)],
    'luftklein': [('papierluft', 4.40, .32), ('papierluft', 11.88, .34), ('papierluft', 17.50, .32), ('papierluft', 14.41, .28), ('zeitungsluft', .15, .26)],
    'landung': [('zu3', .03, .45), ('zu2', .08, .34), ('karton7', .05, .32), ('zu4', 2.50, .22), ('seite6', .80, .40), ('zu4', .22, .36), ('karton3', .05, .40), ('zu3', .03, .40)],
    'klapp': [('zu4', .22, .40), ('karton3', .05, .45), ('zu2', .08, .36), ('karton7', .05, .34), ('zu3', .03, .45), ('zu4', 2.48, .26), ('zu5', 1.56, .46), ('karton5', .68, .30), ('zu4', 7.76, .22)],
    'gross': [('zu5', 0., .50), ('zu5', 3.0, .44), ('zu5', 4.48, .56), ('zu5', 1.56, .50)],
    'zug': [('zug3', .10, .76), ('zug7', 7.40, 1.50), ('zug9', .04, .38), ('zug4', .03, .84), ('zug7', 13.48, 1.38), ('zug6', .02, .74), ('zug7', 9.52, 1.38), ('zug7', .24, 1.50)],
    'auf': [('auf2', .10, .80), ('auf4', .05, .80), ('auf1', 1.40, .76), ('auf5', .06, .62), ('auf2', 1.02, .86), ('auf4', 1.30, .90), ('auf5', 1.10, .84), ('auf3', 45.0, .78), ('auf3', 36.06, .70)],
    'muenze': [('kartonmuenze1', 0., .40), ('kartonmuenze1', 1.42, .36), ('muenzpapier', 0., .42), ('kartonmuenze1', 2.94, .36), ('kartonmuenze1', 4.59, .38)],
    'muenzen': [('kartonmuenze2', 0., .48), ('kartonmuenze2', 2.70, .80), ('kartonmuenze2', 1.25, .46), ('kartonmuenze2', 4.65, .80), ('muenzkarton2', .08, .58)],
    'stempel': [('stempel2', 2.04, .33), ('stempel2', 0., .24), ('stempel2', 3.29, .34), ('stempel2', .88, .26)],
    'riss': [('riss3', .26, 1.02), ('riss1', 1.70, .92), ('riss1', 3.64, 1.30), ('riss3', 1.55, .70), ('riss1', .33, .46)],
    'kalender': [('kalender1', .34, .42), ('kalender2', .12, .36), ('riss1', .33, .46)],
    'rascheln': [('rascheln2', 1.72, .82), ('rascheln1', 3.78, .42), ('rascheln3', .24, .54), ('rascheln1', 2.84, .74), ('rascheln2', 4.02, .70), ('rascheln1', 4.32, .42)],
    'flattert': [('flatter1', .40, 1.6), ('flatter2', .30, 1.6), ('flatter1', 2.60, 1.7), ('flatter2', 3.0, 1.7)],
    'klick': [('dreh', 0., .30), ('kartonmuenze1', 5.76, .12), ('karton7', .05, .25)],
    'roll': [('rollen2', 1.0, 4.4), ('rollen4', .20, 1.15), ('rollen1', .10, 2.4)],
}
IDX = {}
def nimm(k, n=None):
    """nächste Aufnahme des Vorrats; mit n die passendste Länge unter den nicht gerade benutzten"""
    v = V[k]; zuletzt = IDX.setdefault(k, []); frei = [i for i in range(len(v)) if i not in zuletzt[-(len(v) - 1):]] if n is None else [i for i in range(len(v)) if i not in zuletzt[-(len(v) * 3 // 5):]]; i = frei[0] if n is None else min(frei, key=lambda i: abs(np.log(v[i][2] / n))); zuletzt.append(i); return v[i]
def passt(v, n, lo=.82, hi=1.25):
    """Aufnahme auf n Sekunden bringen: Tempo in Grenzen, Rest abschneiden → (a, d, r)"""
    _, a, d = v; r = float(np.clip(d / n, lo, hi)); return dict(a=a, d=min(d, n * r), r=r)
glocke_ = lambda n, e=.45: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** e) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Schiebebewegung (s5): in der Mitte am schnellsten, dort am lautesten
def lang(name, a, d, n, X=.12):
    """Ausschnitt so oft überblendet aneinandersetzen, bis n Sekunden voll sind; legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}'
    if k not in CA:
        x = s(name)[int(a * SR):int((a + d) * SR)]; m = np.sqrt(lp((x ** 2).mean(1), 2.5).clip(1e-9)); x = x / (m + .1 * m.max())[:, None] ** .7; j = int(X * SR); b = np.linspace(0, 1, j)[:, None] ** .5; y = x
        while len(y) < n * SR: y = np.concatenate([y[:-j], y[-j:] * b[::-1] + x[:j] * b, x[j:]])
        CA[k] = y[:int(n * SR)]
    return k

# ==== Umblättern: das Leitgeräusch. Die stehenden Teile legen sich (leise), die Kartonseite hebt sich, streicht durch die Luft und legt sich satt ab; danach richten sich die Papierteile auf ====
def umblaettern(i, t, d):
    n = d * 1.12; v = nimm('seite'); lu, la = nimm('luft'), nimm('landung'); eigen = any(e['art'] in ('auf', 'auf_gross') and t + .2 < e['t'] < t + d + .7 for e in EV)
    with Klang(t, -4.5, f'Umblättern auf Doppelseite {i + 2}', art='blaettern', tief=3.) as k:
        k.lage(v[0], -.03, 0., **passt(v, n, .86, 1.12), fi=.03, fo=.22, h=90, zu=((0, .75), (.30 * d, 1.), (.62 * d, .9), (n, .35)), p=(-.10, .10)[i % 2]); k.lage(lu[0], .20 * d, -4., lu[1], lu[2], .06, .12, .62, f=5200, h=70, satt=.3, p=(.14, -.14)[i % 2])
        k.lage('klappen', -.10, -12., 8.42, .24, .01, .1, .95 + .05 * (i % 3)); k.lage('wackel2', .10 * d, -9., .05, .60, .03, .25, .92 + .05 * (i % 3), h=70, satt=.3); k.lage(la[0], .91 * d, -3., la[1], la[2], .003, .20, .86, auf=True, satt=.4); k.lage('karton1', .91 * d, -4., .02, .45, .003, .30, .78 + .03 * (i % 3), tief=True, auf=True, satt=.5)
    if not eigen: a = nimm('auf'); Klang_(t + .70 * d, -15., f'… Papierteile der Doppelseite {i + 2} richten sich auf', a, .75)
def Klang_(t, pegel, was, v, n, x=0., **q):
    with Klang(t, pegel, was, x) as k: k.lage(v[0], 0., 0., **passt(v, n), fi=.05, fo=.3, h=110, **q)
for i, (a, d) in enumerate(WENDEN): umblaettern(i, a, d)
# Zurückblättern: Seite für Seite, wird dichter und voller, die letzte legt sich satt ab
for j, i in enumerate(range(NW - 1, -1, -1)):
    m = zb(i) + .5 * ZUR[1]; v = nimm('flap'); lu = nimm('luft')
    with Klang(m, -9. + 3.5 * j / (NW - 1), 'Das Buch blättert zurück, Seite für Seite' if j == 0 else None, art='zurueck', tief=3.) as k: k.lage(v[0], -.10, 0., v[1], v[2], .01, .14, 1.02 + .04 * (j % 3), h=100, p=(-.22, .16, -.05, .24)[j % 4]); k.lage(lu[0], -.17, -5., lu[1], lu[2], .04, .10, .95, f=6000, h=90, p=(.18, -.18)[j % 2])
with Klang(zb(NW - 1) + .15, -13., '… Fächer aus vielen Seiten darunter') as k: n = ZENDE - zb(NW - 1) - .2; k.lage(lang('flick3', .72, 1.04, n), 0., 0., 0., n, .25, .25, h=300, f=9000, zu=((0, .4), (.6 * n, 1.), (n, .8)))
with Klang(ZENDE - .05, -4., '… die letzte Seite liegt: satter Schlag', sitz=0., tief=4.) as k: k.lage('zu5', 0., 0., 3.0, .44, .003, .22, .84, auf=True, satt=.5); k.lage('karton1', 0., -2., .02, .5, .003, .3, .74, tief=True, auf=True, satt=.6); k.lage('zu3', .005, -8., .03, .5, .003, .2, .9, auf=True)

# ==== Ereignisse der Doppelseiten ====
PEGEL = dict(zug=-14., zug_gross=-8., klapp=-8.5, klapp_gross=-4., auf=-13., auf_gross=-8., muenze=-15., muenzen=-12., rad=-17., stempel=-9., riss=-10., faehrt=-19., bremst=-14., klick=-15., glocke=-9., schulglocke=-14., sirene_kurz=-20., flattert=-17., rascheln=-18., kalender=-11., falten=-12., blaettern=-10.)
RANG = dict(klapp_gross=9, glocke=8, zug_gross=8, auf_gross=7, stempel=7, riss=7, schulglocke=7, falten=6, kalender=6, muenzen=6, klapp=6, blaettern=5, bremst=5, muenze=4, auf=4, sirene_kurz=4, faehrt=4, zug=3, rad=3, klick=2, flattert=1, rascheln=1)
def dichte(EV):
    """Weniger ist mehr: Gleiches kurz hintereinander wird leiser, bei Gedränge fällt das Unwichtigste weg, viele gleiche Ereignisse einer Doppelseite treten zurück. Der Einstieg (erste 2,6 s) bleibt unangetastet."""
    gut = []
    for e in EV:
        e['db'] = PEGEL[e['art']]; r = RANG[e['art']]
        if e['t'] < 2.6 and e['seite'] in (0, 1): e['db'] += (9. if e['d'] is None else 6.) if e['art'] == 'zug' else 8. if e['art'] == 'zug_gross' else 7. if e['art'] == 'klapp_gross' else 3.; gut.append(e); continue
        nah = [q for q in EV if q is not e and abs(q['t'] - e['t']) < .45 and q['art'] != 'faehrt' and RANG[q['art']] > r]
        if len(nah) >= 3 and r < 5 or r <= 1 and any(q['art'] == e['art'] and e['t'] - q['t'] < 1.2 for q in gut[-6:]) or r <= 1 and any(-.2 < e['t'] - a < d for a, d in WENDEN): print(f"weggelassen (zu dicht): {e['t']:.2f} {e['art']} {e['was']}"); continue
        e['db'] -= 1.8 * min(3, sum(q['art'] == e['art'] and 0 <= e['t'] - q['t'] < 1.3 for q in gut)) * (e['t'] < ZENDE - .2)          # am Schluss bauen sich die Häuser bewusst hörbar eines nach dem anderen auf
        e['db'] -= 1.2 * min(4, max(0, sum(q['art'] == e['art'] and q['seite'] == e['seite'] for q in gut if q['t'] > 5) - 3)) * (e['t'] < ZENDE - .2); gut.append(e)
    return gut
def spiel(nr, e):
    t, d, x, art, was, db = (e[q] for q in ('t', 'd', 'x', 'art', 'was', 'db')); frueh = t < 2.6 and e['seite'] in (0, 1); S = lambda sitz=None, tief=4., t_=None: Klang(t if t_ is None else t_, db, was, x, art, sitz, tief)
    if art == 'zug':
        if d is None:          # kurzer Ruck an der Lasche: Karton greift und gleitet ein Stück
            with S(0. if frueh else None) as k:
                if frueh: k.lage('zug10', .01, 0., .05, .50, .003, .16, .95, auf=True, satt=.4); k.lage('karton2', 0., -4., .02, .30, .002, .15, 1.05, auf=True, satt=.6); k.lage('zug9', .05, -7., .05, .36, .02, .12, .9)
                else: k.lage('zug9', -.03, 0., .04, .38, .02, .12, .95 + .1 * (nr % 2)); k.lage('karton7', .02, -8., .05, .2, .003, .1, 1.2, auf=True)
        else:
            v = nimm('zug', d)
            with S() as k: q = passt(v, d, .85, 1.3); n = q['d'] / q['r']; k.lage(v[0], max(0, d - n) * .5, 0., **q, fi=.03, fo=.10, h=150, zu=glocke_(n)); n = min(d, 1.25); k.lage('zug8', (d - n) * .5, -7., .05, min(1.0, n * .85), .05, .15, .85, h=80, f=3500, zu=glocke_(n))
    elif art == 'zug_gross':
        d = d or 1.1; n = d + (.35 if frueh else .1)
        with S(None, 5.) as k:
            v = (.90, 1.05)[nr % 2]; k.lage(lang('zug2', .14, .90, n * v), 0., 0., 0., n * v, .05, .25, v, h=70, satt=.3, zu=((0, .30), (.25 * n, .60), (.60 * n, 1.), (.80 * n, .65), (n, .12)), p=-.08); k.lage(lang('zug1', .12, .56, n), 0., -4., 0., n, .08, .25, 1., h=200, zu=glocke_(n, .5), p=.14); k.lage(lang('zug8', .1, .8, n * .8), 0., -3., 0., n * .8, .06, .25, .8, h=60, f=3000, satt=.4, zu=glocke_(n, .4))
            k.lage('zug5', .1 * n, -10., .10, min(1.9, n), .1, .3, 1., h=900, zu=glocke_(min(1.9, n), .6)); k.lage('papierluft', .30 * n, -5., 9.02, .34, .08, .14, .55, f=4000, h=60, satt=.3)
    elif art == 'klapp':
        t0 = t + d if d else t; v = nimm('klapp'); lu = nimm('luftklein')          # mit bis = Klappweg: Der Schlag sitzt am Ende
        with S(0., 3.5, t0) as k: k.lage(v[0], 0., 0., v[1], v[2], .003, .16, .94 + .07 * (nr % 3), auf=True, satt=.4); k.lage('karton1', 0., -5., .02, .36, .003, .24, .95 + .08 * (nr % 3), tief=True, auf=True, satt=.5); k.lage(lu[0], -.02 - lu[2] / .8 * .8, -7., lu[1], lu[2], .06, .06, .8, h=200, f=7000); k.lage('wackel2', .05, -14., .08, .5, .02, .35, 1.25, h=120)
    elif art == 'klapp_gross':
        t0 = t + d if d else t; v = nimm('gross'); lu = nimm('luft'); w = min(1.12, d or 1.12)
        with S(0., 5., t0) as k:
            k.lage(v[0], 0., 0., v[1], v[2], .002, .24, .84, auf=True, satt=.6); k.lage('karton1', 0., 0., .02, .60, .002, .40, .72, tief=True, auf=True, satt=.8); k.lage('zu1', 0., -1., .06, .5, .002, .30, 1.1, tief=True, auf=True, satt=.9); k.lage('karton5', .004, -6., .68, .32, .002, .18, .9, auf=True, satt=.3); k.lage('karton3', .012, -7., .05, .6, .002, .3, .82, auf=True, p=.15)
            k.lage(lu[0], -.02 - lu[2] / .60 * .82, -5., lu[1], lu[2], .12, .05, .60, f=5000, h=60, satt=.3); k.lage('deckel2', -w, -11. if frueh else -14., .22, w * .9, .25, .05, .9, h=110, f=6500, zu=((0, .2), (.55 * w, .55), (w, 1.))); k.lage('wackel3', .06, -12., 1.0, .95, .02, .75, 1.1, h=90)          # Luftzug und knickender Karton davor, danach zittert das Papier nach
    elif art == 'auf' and d and d > .95:          # mehrere Teile schieben sich nacheinander hoch
        m = int(np.clip(round(d / .45), 2, 4))
        with S(None, 3.) as k:
            for j, u in enumerate(np.linspace(0, d - .45, m)): v = nimm('auf'); k.lage(v[0], u, -1.5 * (j % 2), **passt(v, .55, .9, 1.25), fi=.05, fo=.25, h=120, p=.24 * (j / (m - 1) - .5)); k.lage('karton7', u + .30, -5., .05, .22, .003, .1, 1.15 + .05 * j, auf=True, p=.24 * (j / (m - 1) - .5))
    elif art in ('auf', 'auf_gross'):          # steht nach einem guten Drittel der Bewegung (0,26 s), federt dann nach
        gr = art == 'auf_gross'; v = nimm('auf'); st = .27 if not gr else .30; r = 1. + .035 * (nr % 5)
        with S(st, 3.) as k:
            q = passt(v, .74, .85, 1.2); n = q['d'] / q['r']; k.lage(v[0], -.02, -2., **q, fi=.05, fo=.30, h=110, zu=((0, .5), (st, 1.), (.5, .55), (n, .2))); la = nimm('landung'); k.lage(la[0], st, 0. if gr else -1., la[1], la[2], .003, .14, 1.08 * r if not gr else .92, auf=True, satt=.4); lu = nimm('luftklein'); k.lage(lu[0], st - .02 - lu[2] / .9 * .7, -7., lu[1], lu[2], .06, .08, .9, h=200)
            if gr: k.lage('auf1', 0., -4., 1.36, .84, .06, .3, .9, h=100, p=-.15); k.lage('karton1', st, -3., .02, .5, .003, .35, .85, tief=True, auf=True, satt=.6); k.lage('wackel2', .10, -6., .05, .62, .05, .3, .95, h=80, p=.12); k.lage('zu5', st, -5., 1.56, .46, .003, .2, 1.05, auf=True)
    elif art == 'muenze':
        v = nimm('muenze')
        if d and d > .5:          # eine Münze rollt
            with S(None) as k: n = min(d, 1.9); k.lage('muenzrollt', 0., 0., 0., min(1.62, n), .05, .25, min(1., 1.62 / n) if n > 1.62 else 1., h=150, f=8000)
        else:
            with S(0.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .12, .92 + .06 * (nr % 3), auf=True, f=9000)
    elif art == 'muenzen':
        d = d or .9; R = np.random.default_rng(round(t * 1000))
        with S(None) as k:
            for j, q in enumerate(np.arange(0, max(.12, d - .25), float(np.clip(d / 7, .19, .55)))): v = nimm('muenzen'); k.lage(v[0], q + .06 * R.random() * (1 + d / 3), -5. * R.random() - 4 * q / d, v[1], v[2], .004, .14, .88 + .22 * R.random(), f=9000, p=.3 * (R.random() - .5))
            n = min(d, 2.8); k.lage('muenzhaufen', 0., -9., 7.15, n, .1, min(.4, n / 2), 1., h=900, f=9000)          # echte Münzen, nur als leiser Glanz
    elif art == 'rad':
        d = min(d or .8, 6.)
        with S(None) as k: k.lage(lang('ratsche4', .10, 3.6, d * .66, .03), 0., 0., 0., d * .66, .03, .12, .66, f=6500, h=180, zu=((0, .7), (.4 * d, 1.), (.85 * d, .7), (d, .5))); k.lage('dreh', d, -1., 0., .3, .002, .12, .8, auf=True, h=120)
    elif art == 'stempel':
        v = nimm('stempel')
        with S(0., 5.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .12, .88, auf=True, satt=.4); k.lage('karton2', 0., -2., .02, .3, .002, .18, .9, auf=True, satt=.6); k.lage('karton1', 0., -4., .02, .4, .002, .25, .9, tief=True, auf=True, satt=.4)
    elif art == 'riss':
        v = nimm('riss', d or .8)
        with S(None) as k: k.lage(v[0], 0., 0., **passt(v, d or .8, .85, 1.2), fi=.01, fo=.12, h=120, f=10000)
    elif art == 'kalender':
        v = nimm('kalender')
        with S(None) as k: k.lage(v[0], -.02, 0., v[1], v[2], .01, .12, .95 + .06 * (nr % 3), h=110, f=10000); q = nimm('flap'); k.lage(q[0], .10, -5., q[1], q[2], .03, .15, 1.15, h=150)
    elif art == 'falten':          # Ziehharmonika: Falz um Falz
        d = d or 1.
        with S(None) as k: k.lage(lang('falten', .10 + 2.2 * (nr % 3), 1.9, d), 0., 0., 0., d, .05, .2, 1., h=110, f=9000); [k.lage('karton7', q, -6. - 1.5 * (j % 2), .05, .2, .003, .1, 1.1 + .06 * (j % 4), auf=True) for j, q in enumerate(np.linspace(.06, max(.1, d - .08), int(np.clip(d / .16, 2, 9))))]
    elif art == 'faehrt':
        d = min(d or 2.5, 12.); v = V['roll'][nr % 3]; mo, ma, md = ('muellwagen1', 2., 6.) if 'müll' in was.lower() else ('transporter3', 22.6, 6.) if re.search('wagen|fahrzeug|auto|bus|lkw|bagger', was.lower()) else (None, 0, 0); fi, fo = min(.5, d / 3), min(.8, d / 2.5)
        with Klang(t, db, was, x, art, None, 0., d + 1.) as k: k.lage(lang(v[0], v[1], v[2], d), 0., 0., 0., d, fi, fo, 1., h=110, f=5000); mo and k.lage(lang(mo, ma, md, d, .4), 0., -6., 0., d, fi, fo, 1., h=80, f=1300, satt=.3)          # Papierscheiben rollen im Schlitz, dahinter kaum hörbar ein Motor
    elif art == 'bremst':
        with S(None) as k: k.lage('zug11', -.02, 0., .12, .50, .02, .25, .92, h=120, f=6000, zu=((0, 1.), (.5, .3))); k.lage('reifen1', 0., -8., .25, .45, .04, .2, .8, f=2200); k.lage('karton7', .30, -4., .05, .25, .003, .12, .9, auf=True)
    elif art == 'klick':
        m = int(np.clip(round((d or 0) / .22), 1, 4))          # mit bis: mehrere leise Klicks nacheinander
        with S(0.) as k:
            for j, q in enumerate(np.linspace(0, d or 0, m)): v = nimm('klick'); k.lage(v[0], q, -2. * j, v[1], v[2], .002, .06, .9, auf=True, h=120, f=8000)
    elif art == 'glocke':
        if re.search('offen|laden|tür|schild|theke', was.lower()): db -= 7.; k = Klang(t, db, was, x, art, 0.); k.lage('ladenglocke1', 0., 0., .96, 1.9, .004, 1.2, 1.06, h=1200, auf=True); k.__exit__(None)          # Ladentür statt Turm
        else:
            with S(0., 2.) as k: k.lage('glocke1', 0., 0., .38, 3.4, .002, 2.8, .94, auf=True)
    elif art == 'schulglocke':
        n = float(np.clip(d or 1., .5, 1.6))
        with S(None) as k: k.lage('schulglocke2', 0., 0., .02, n + .9, .004, .9, .94, f=7500, h=300, zu=((0, 1.), (n, .9), (n + .9, .25)))
    elif art == 'sirene_kurz':
        with S(None) as k: k.lage('martinshorn', 0., 0., 1.18, 1.55, .06, .45, .985, f=2600, h=250)          # Quarte wie in Deutschland (440 und 585 Hz)
    elif art == 'flattert':
        v = nimm('flattert'); n = min(d or .8, 4.)
        with S(None) as k: k.lage(lang(v[0], v[1], v[2], n), 0., 0., 0., n, min(.15, n / 3), min(.4, n / 2), 1., h=140, f=6500)
    elif art == 'blaettern':          # kleine Seite innerhalb einer Doppelseite
        v = nimm('flap')
        with S(None) as k: k.lage(v[0], 0., 0., **passt(v, d or .5, .9, 1.25), fi=.01, fo=.15, h=100)
    else:
        v = nimm('rascheln', d or .6)
        with S(None) as k: k.lage(v[0], 0., 0., **passt(v, min(d or .6, 1.2), .85, 1.25), fi=.05, fo=.25, h=130, f=9000)
GUT = dichte(EV)
for nr, e in enumerate(GUT):
    try: spiel(nr, e)
    except Exception as f: print(f"ACHTUNG: {e['t']:.2f} {e['art']} {e['was']} ließ sich nicht vertonen: {f!r}")
q = [e for e in GUT if e['art'] == 'auf_gross' and e['t'] > ZENDE]          # Bevor das Theater am Schluss aufsteht, gleitet die große rote Lasche wieder ins Buch (s1_stadt.js)
if q:
    with Klang(q[-1]['t'] - 1., -15., 'Die große rote Lasche gleitet zurück ins Buch') as k: k.lage(lang('zug2', .14, .90, .95), .05, 0., 0., .95, .1, .2, 1., h=130, f=6000, zu=glocke_(.95)); k.lage('zug5', .05, -6., .1, .9, .1, .2, 1., h=900, zu=glocke_(.9))
with Klang(FOLGEN[0] + .06, -20., 'Blase „Folgen“ erscheint (sehr leise)') as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True, p=.35)
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): 0,35 s, 17 dB leiser, macht die trocken aufgenommenen Papiere größer
R = np.random.default_rng(7); n = int(.45 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .075)[:, None]; h[:int(.011 * SR)] = 0; h = band(h, 180, 4200); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-17 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik „Displaced“ ab Takt 20 der Aufnahme: fünf ruhige Takte für den Einstieg, voller Beat ab 10,91 s („Dafür schrumpft …“), Atempause 43,6–45,8 s unter dem Umblättern zur Schule ====
mu = s('musik'); i0 = round(19 * 240 / 110 * SR); X = int(.05 * SR); k = np.linspace(0, np.pi / 2, X)[:, None]; mus = mu[i0:i0 + N].copy(); mus[-X:] = mus[-X:] * np.cos(k) + mu[i0 - X:i0] * np.sin(k)

# ==== Mischung auf dem Ring (dreimal hintereinander filtern, die Mitte nehmen) ====
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)).mean(1), 4); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = mid(lp(1 - .42 * ve, 3))[:, None]
SP = (500, 4000); fx = np.tanh(fx / .62) * .62          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
WO = [dict(w, a=w['a'] + VS, b=w['b'] + VS) for w in json.load(open(f'{ALT}/voice/worte.json', encoding='utf-8'))]; x = T3(fx); u, o = mid(lp(x, 440)), mid(hp(x, 4600)); m = fx - u - o; sb = lambda x: mid(band(T3(x), *SP)); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w['a'] for w in WO]; WB = []
for w, n in zip(WO, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w['b'] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w['b'] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); VQ = np.where(WA < 3., VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ); SOLL = np.where(WA < 1.2, 5., np.where(WA < 3., 6., 10.2)); GW = np.zeros(len(WA)); VORL = np.where(WA < 3., .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, E('steuer') + VS, E('steuer') + VS + .38, L - .3, L), (1, 1, 0, 0, 1))[:, None]
def kurve():
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang, in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VORL[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VORL[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < 280 and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 9, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
for _ in range(12):
    g = kurve(); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; y = u * q(.45 * (1 - an[:, 0])) + m * q(1.) + o * q(.60 - .3 * an[:, 0]); z = sb(y); zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0)
fxn = y
msh = mid(T3(mus) - .6 * lp(T3(mus), 120)); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20)
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/popup_{os.getpid()}_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); G = 0.; ziel = f'{D}/mix_popup_{kind}.flac'
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS'
    for _ in range(6):                                      # Lautheit −14 LUFS einmessen (nur der mittlere Umlauf)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rms(band(T3(x), *SP), .05)[N:2 * N:480]; a, f_, u = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); breit = rms(band(T3(fxn), 200, 8000), .05)[N:2 * N:480] / VREF
    fertig = {k: s(f'{D}/mix_popup_{k}.flac') for k in ('music', 'nomusic')}; print(len(EV), 'Ereignisse,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N)
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(20 * SR), int(24 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    if FEHL: print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); W = [(f"{w['text']} {KL(w['a'])}", 10 * np.log10(v / fq[i].mean()), w['a']) for w, v, i in zip(WO, VQ, IX)]
    i = np.concatenate([IX[k] for k in np.where(WA < 3)[0]]); i = i[vq[i] > laut * .01]; print('Erste 3 s: Geräusche', round(float(10 * np.log10(vq[i].mean() / fq[i].mean())), 1), 'dB unter der Stimme (500–4000 Hz, nur gesprochene Stellen)'); print('Abstand Stimme zu Geräuschen je Wort (dB), erste 3 s:', ', '.join(f'{w} {d:.0f}' for w, d, t in W if t < 3), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in W if q[2] >= 3), key=lambda q: q[1])[:12]), '| unter 9 dB:', sum(d < 9 for _, d, t in W if t >= 3), '| unter 5 dB am Anfang:', sum(d < 5 for _, d, t in W if t < 3))
    # 3. Verlauf
    top = []; b2 = breit.copy()
    for _ in range(8): j = int(np.argmax(b2)); top.append((j / 100, dB(breit[j]))); b2[max(0, j - 40):j + 40] = 0
    print('Lauteste Stellen der Geräusche (dB gegen das laute Zehntel der Stimme):', ', '.join(f'{KL(t)} s {v:+.1f}' for t, v in top)); print('Geräusche je Sekunde (lautestes 50-ms-Stück):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB'); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; print('\n'.join(zeilen)); f = f'{D}/SOUNDS.md'
    if os.path.exists(f) and EDAT == f'{D}/ereignisse.json': q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/popup_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32))
