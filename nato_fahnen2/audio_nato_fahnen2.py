# Ton „Was wäre, wenn Deutschland aus der NATO austritt?“, Film „32 Fahnen“, zweite Fassung mit Militär: nahtlose Schleife in Stereo (63,2727 s, 3.037.091 Samples bei 48 kHz)
#   python audio_nato_fahnen2.py [-v]     → mix_nato_fahnen2_music.flac (mit Musik) und mix_nato_fahnen2_nomusic.flac (nur Stimme und Geräusche)
#   -v              druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
#   --musik=a|b|c   anderes Musikstück aus ../nato/musik2.md; b ist die Vorgabe, a und c schreiben mix_nato_fahnen2_music_a.flac bzw. _c.flac
#   --zeiten        druckt nur, welche Zeiten aus src/zeit.js kommen und welche noch vorläufig sind
# Alle Zeiten kommen beim Start aus src/zeit.js (und den Teilen zeit_a, zeit_b, zeit_c). Fehlt ein Name, gilt der Rückfall aus der Tabelle ZEITEN; heißt er im Film anders, genügt ein Eintrag in ANDERS.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter, und die Jets des ersten Bilds sind schon am Schluss zu hören. Quellen und Epidemic-Nummern: SOUNDS.md, Musik: ../nato/musik2.md
# Wünsche des Nutzers: Musik treibend und gut hörbar, Geräusche nicht allzu laut und nie über der Stimme, klare Treffer statt Teppich. „Dafür“ und „Dagegen“, „Drinbleiben“ und „Rausgehen“ klingen gleichwertig. Keine Schüsse, Explosionen, Sirenen, Raketen.
import sys, os, re, json, glob, wave, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); NA = f'{W}/nato'; TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv
Q = {}
for o in ('zugewandert', 'ohnesteuern', 'steuern_popup', 'zeichen', 'urlaub2027', 'maenner45', 'neuwahl', 'nato'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')})          # die Aufnahmen für diesen Film gehen vor

# ==== Stellschrauben ====
MUSIK_DB = -13.5         # Musik über 250 Hz gegen die Stimme
SCHUTZ = (10.5, 9.5)     # so viele dB bleibt die Musik mindestens unter jedem Wort: zwischen 200 und 4000 Hz, zwischen 500 und 4000 Hz (weicht dort bis zu 14 dB aus, Trommeltiefe und Glanz bleiben stehen)
EINSTIEG = 0.            # so viele dB lauter (+) oder leiser (−) werden die Geräusche im ersten Satz …
DANACH = 0.              # … und alle danach
ABSTAND = (6.0, 12.5)    # so viele dB bleiben die Geräusche im Sprachband unter jedem Wort: im ersten Satz, danach
AUSGLEICH = .35          # „Dagegen“ um so viele dB lauter und „Dafür“ ebenso viel leiser, damit beide nach dem Ausweichen gleich laut sind (die Prüfung mit -v druckt den Unterschied)

# ==== Zeiten: (Teil, Name, vorläufiger Wert, Bedeutung). Zahl = Schlag, [von, bis] = Bewegung, längere Liste = Reihe von Schlägen ====
_i = np.arange(30)
ZEITEN = [
    # Satz 1: Hook
    ('a', 'jetsUeberKopf', 0.52, 'vier Jets donnern über Masten und Kamera (lautester Punkt; sie nähern sich schon ab 1,5 s davor, also vor der Naht)'),
    ('a', 'sogReisst', [0.25, 1.3], 'Sog der Jets: alle Flaggen schlagen um, Gischt fegt über den Stein'),
    ('a', 'wolkeEins', [0.78, 0.96], 'die Kamera reißt durch eine Wolke, dahinter ist sie über den Wolken'), ('a', 'schnittHimmel', 1.01, 'ab hier Raute über dem Wolkenmeer'), ('a', 'jetBrichtAus', [2.14, 3.1], 'der deutsche Jet kippt aus der Raute'), ('a', 'wischJet', 3.11, '„austritt“: Er fegt dicht an der Linse vorbei, dahinter steht der deutsche Mast'),
    # 2 Schreiben
    ('a', 'schreibenLos', 3.84, 'die Hand lässt das Schreiben los'), ('a', 'briefFlug', [3.86, 6.28], 'das Schreiben fliegt'), ('a', 'briefVorbei', [4.50, 4.72, 4.86, 5.38, 5.46], 'Masten und Figuren huschen am Schreiben vorbei'), ('a', 'briefGegriffen', 6.29, '„genügen“: Die zweite Hand greift zu'), ('a', 'wischBriefEins', 6.909, 'das Schreiben füllt das Bild (Wischer)'),
    # 3 Bundestag
    ('a', 'reichstagFlug', [6.9, 9.8], 'Flug um das Reichstagsgebäude'), ('a', 'saalLichtAus', [9.16, 9.4], '„abstimmen“: Im Plenarsaal gehen die Lichter aus'), ('a', 'wischBriefZwei', 9.929, 'zweiter Wischer mit dem Schreiben'),
    # 4 75 Jahre
    ('g', 'jahre', [[1949, 10.40], [1952, 10.82], [1955, 11.04], [1982, 11.34], [1999, 11.56], [2004, 11.76], [2009, 11.94], [2017, 12.09], [2020, 12.21], [2023, 12.33], [2024, 12.45], [2026, 12.80]], 'Zähler springt, Flaggen oben, Figuren treten an ihre Masten'), ('a', 'postenDa', 0.04, 'so viel nach dem Jahr steht die Figur'),
    ('a', 'gruss', [13.6, 13.8], '„ausgetreten“: Alle 32 salutieren gleichzeitig'), ('a', 'fahrzeugLichtAn', 13.67, 'Fahrzeuge im Außenring schalten ihre Lichter ein'),
    # 5 Ein Jahr
    ('a', 'panzerRollt', [12.7, 14.92], 'der deutsche Panzer rollt auf das Zifferblatt'), ('a', 'panzerSteht', 14.92, 'er bremst und steht'), ('a', 'turmDreht', [15.1, 16.62], 'der Turm dreht einmal ganz herum'), ('a', 'turmRastet', 16.62, '„Mitglied“: Der Turm rastet auf der 12 ein'), ('a', 'kameraFaellt', [16.9, 17.7], 'die Kamera fällt zum deutschen Mast'),
    # 6 Artikel 5
    ('a', 'leineZuege', [17.55, 17.842, 18.133, 18.425, 18.717, 19.085], 'die Flagge wird in sechs Zügen eingeholt'), ('a', 'stoffGenommen', [18.9, 19.42], 'die Soldaten nehmen den Stoff in die Arme'), ('a', 'bandReisst', [18.8, 19.15], '„weg“: Das goldene Band reißt auf'), ('a', 'bandSchliesst', [21.12, 21.62], 'es schließt sich an Deutschland vorbei'),
    # 7 Angriff auf einen
    ('a', 'mastGluehtRot', 20.24, '„einen“: Ein Mast glüht rot auf'), ('a', 'fahrzeugeRichten', [20.66, 20.8, 21.02, 21.16, 21.36, 21.5, 20.84, 21], 'Beginn der Drehung je Fahrzeug (sechs Türme, dann zwei Startbehälter)'), ('a', 'fahrzeugRichtDauer', 0.62, 'so lange dreht jedes'), ('a', 'alarmJetsNah', 21.55, '„alle“: Zwei Jets im Alarmstart'), ('a', 'wischFlagge', 21.907, 'eine Flagge schlägt durchs Bild (Wischer)'), ('a', 'leererMast', [20.95, 21.3], 'kaltes Licht auf dem leeren deutschen Mast'),
    # 8 EU
    ('b', 'flagge_wird_gebracht', [21.75, 23.25], 'ein Soldat trägt die deutsche Flagge zum Europaplatz (3,2 m, Schritte)'), ('g', 'euroHoch', [23.34, 24.74], 'Europaflagge und deutsche Flagge werden gehisst'), ('b', 'euReiheTrittVor', [22.86, 23.02, 23.18, 23.34, 23.5, 23.66], 'sechs EU-Soldaten treten nacheinander vor'), ('b', 'euReiheDauer', 1.05, 'so lange braucht jeder, am Ende schließt er die Hacken'), ('b', 'band_laeuft_durch', [23.95, 24.8], 'das blaue Band läuft durch die Hände'), ('b', 'band_hakt_ein', 24.8, '„EU“: Das blaue Band wird zugehakt'),
    # 9 ohne die USA
    ('b', 'heli_tuer_zu', [25.7, 25.92], 'der US-Soldat ist eingestiegen, die Schiebetür fährt zu'), ('b', 'rotorwind_trifft_flaggen', 25.4, 'der Rotorwind peitscht Wasser auf, der Hubschrauber kommt ins Bild'), ('b', 'heli_rotor', [24.4, 27], 'der Rotor läuft hoch'), ('b', 'heli_hebt_ab', 26.05, 'der Hubschrauber hebt ab'), ('b', 'heli_ueber_uns', 26.86, 'er ist dicht über der Kamera (lautester Punkt)'), ('b', 'wischer_himmel', 26.947, 'Schnitt am Himmel zum Flugplatz'), ('b', 'heli_kommt_von_hinten', 27.4, 'er fliegt nach rechts oben davon'),
    # 10 und 11 Stützpunkte
    ('b', 'transporter_rollt_heran', [27, 28.95], 'das Transportflugzeug rollt auf die Kamera zu'), ('b', 'transporter_bremst', [28.95, 30.02], 'es bremst'), ('b', 'transporter_nickt', 30.02, 'es steht, die Federung nickt'), ('b', 'kloetze_rutschen', [29.98, 30.42], 'zwei Gruppen Bremsklötze rutschen vor die Räder'), ('b', 'triebwerke_laufen_aus', [30, 32.4], 'die Triebwerke laufen aus'), ('b', 'unter_der_tragflaeche', [30.65, 31.35], 'die Kamera taucht unter der Tragfläche durch'),
    # 12 Fristen
    ('b', 'lichter_laufen', [31.55, 33.42], 'Randlichter gehen der Reihe nach an, 24 Monate'), ('b', 'nato_stoppt', 32.5, 'links ist nach einem Jahr Schluss'), ('b', 'stuetzpunkte_am_ziel', 33.42, 'rechts nach zwei Jahren'), ('b', 'muenze_steigt', [34.36, 35.32], 'eine Münze steigt von unten ins Bild'), ('b', 'wischer_muenze', 34.986, 'eine Münze füllt das Bild (Wischer)'),
    # 13 zehn Euro
    ('b', 'muenzeSchlag', [36.0, 36.2727, 36.5455, 36.8182, 37.0909, 37.3636, 37.6364, 37.9091, 38.1818, 38.4545], 'zehn Münzen schlagen auf, die zehnte auf „Euro“'), ('b', 'letzte_muenze_taumelt', [38.455, 39.45], 'die zehnte taumelt aus'),
    # 14 1.700 Euro
    ('b', 'muenzenHuepfen', [39.95, 40.17, 40.36, 40.54, 40.72, 40.9, 41.1, 41.34, 41.55, 41.75], 'der Boden bebt, die zehn Münzen hüpfen'), ('b', 'panzer_rollt_heran', [38.6, 41.42], 'der deutsche Panzer rollt ins Bild'), ('b', 'panzer_bremst_am_stapel', [40.05, 41.42], 'er bremst'), ('b', 'panzer_steht_am_stapel', 41.42, 'er bremst und nickt'), ('b', 'muenzen_stuerzen', [41.16, 42.36], '1.690 Münzen stürzen herab'), ('b', 'erste_welle_schlaegt_auf', 41.2, 'die ersten Münzen treffen den Stein'), ('b', 'letzte_muenzen_rollen', [42.36, 42.95], 'die letzten rollen bis an die Kette'),
    # 15 Hinaus
    ('c', 'brief_fliegt_zum_posten', [43.6, 44.28], 'das Schreiben fliegt zum Posten'), ('c', 'posten_greift_brief', 44.28, 'er greift es'), ('c', 'balken_schwingt_auf', [44.26, 44.86], 'der Schlagbaum schwingt hoch'), ('c', 'panzer_faehrt_hinaus', [43.35, 45.53], 'der Panzer fährt hinaus'), ('c', 'wischer_panzer', 45.525, 'seine Seite füllt das Bild'),
    # 16 Zurück
    ('c', 'balken_faellt', [45.72, 46.14], 'der Schlagbaum fällt'), ('c', 'balken_schlaegt_auf', 46.14, 'er schlägt in die Gabel'), ('c', 'panzer_bremst_vor_balken', [45.6, 46.62], 'der gewendete Panzer bremst'), ('c', 'panzer_nickt_davor', 46.62, 'er steht, der Bug nickt'),
    ('c', 'lampen_gruen', [round(float(v), 3) for v in 46.72 + 1.46 * (_i / 29) ** .90], 'dreißig grüne Lampen'), ('c', 'letzte_hand', 48.76, '„Ja“: Der letzte hebt die Hand'), ('c', 'letzte_lampe', 48.8, 'die 31. Lampe'), ('c', 'balken_geht_auf', [49.18, 49.74], 'der Schlagbaum geht auf'), ('c', 'panzer_rollt_an', 49.16, 'der Panzer fährt an'), ('c', 'schnitt_himmel', 49.904, 'durch die Wolke in den Himmel'),
    # 17 Dafür
    ('c', 'jet_aus_der_wolke', 50.04, 'der deutsche Jet kommt allein aus der Wolke'), ('c', 'rolle_ganz', [50.72, 51.67], 'eine ganze Rolle'), ('c', 'freie_kurve', [51.75, 53.35], '„freier“: Er zieht eine weite Kurve'),
    # 18 Dagegen
    ('c', 'schnitt_dagegen', 53.424, 'ein fünfter Jet wischt durchs Bild, dahinter „Dagegen“'), ('c', 'jets_aus_der_wolke', 53.58, 'der Jet mit drei Begleitern'), ('c', 'begleiter_drehen_ab', [54.35, 54.95, 55.5], 'die Begleiter drehen nacheinander ab'),
    # 19 Wahl
    ('c', 'formation_zieht_vorbei', [56.98, 57.7], 'die Formation mit der Lücke zieht vorbei'), ('c', 'neigt_sich_links', [57.4, 57.92], '„Drinbleiben“'), ('c', 'neigt_sich_rechts', [58.2, 58.74], '„Rausgehen“'),
    # 20 Rücklauf
    ('c', 'ruecklauf_beginnt', 60.26, 'alles läuft rückwärts'), ('c', 'jet_zurueck_in_die_luecke', [60.3, 60.86], 'der Jet zurück in die Lücke'), ('c', 'schnitt_platz', 61.143, 'durch die Wolken zurück zum Platz'), ('c', 'brief_fliegt_zurueck', [61.46, 62.08], 'das Schreiben fliegt zurück'), ('c', 'brief_in_der_hand', 62.08, 'es ist wieder in der Hand'), ('c', 'jets_fliegen_rueckwaerts', [61.95, 62.55], 'die Jets fliegen rückwärts weg'), ('g', 'flaggeHoch', [61.05, 62.55], 'die deutsche Flagge steigt wieder'), ('c', 'normales_tempo', 62.6, 'normales Tempo, die Jets kommen wieder'),
]
ANDERS = {          # heißt eine Bewegung im Film anders als oben: 'Name oben': 'Name in zeit_*.js' oder eine Funktion der Zeiten, etwa 'heli_ueber_uns': lambda T: T['b']['heli_hebt_ab'] + 1.1
}
def lies_zeiten():
    ruf = lambda f: subprocess.run(['node', '--input-type=module', '-e', f"import {{pathToFileURL as p}} from 'node:url'; const m = await import(p({json.dumps(f)}).href); console.log(JSON.stringify({{T: m.T, L: m.L, S: m.S}}))"], capture_output=True, encoding='utf-8')
    r = ruf(f'{D}/src/zeit.js')
    if r.returncode: print('ACHTUNG: src/zeit.js lässt sich nicht lesen, es gelten überall die vorläufigen Zeiten:', (r.stderr.strip().splitlines() or ['?'])[-1]); r = ruf(f'{NA}/src/zeit.js')
    return json.loads(r.stdout)
_z = lies_zeiten(); _T = _z.get('T') or {}
class Zeiten(dict): __getattr__ = dict.__getitem__
T, OFFEN = Zeiten(), []
for teil, name, vorl, was in ZEITEN:
    a = ANDERS.get(name, name); w = a(_T) if callable(a) and _T else (_T.get(teil) or {}).get(a, _T.get(a) if isinstance(a, str) and teil == 'g' else None)
    if w is None: OFFEN.append((teil, name, vorl, was)); w = vorl
    if isinstance(vorl, list) and len(vorl) == 2 and not isinstance(w, list): w = [w, w + vorl[1] - vorl[0]]          # erwartet eine Dauer, bekommt einen Schlag
    if isinstance(vorl, list) and len(vorl) > 2 and not isinstance(w, list): w = [v + w - vorl[0] for v in vorl]          # erwartet eine Reihe, bekommt nur ihren Anfang
    if not isinstance(vorl, list) and isinstance(w, list): w = w[0]
    T[name] = w
print(f'Zeiten: {len(ZEITEN) - len(OFFEN)} aus src/zeit.js, {len(OFFEN)} vorläufig' + (': ' + ', '.join(f'{t}.{n}' for t, n, _, _ in OFFEN) if OFFEN else ''))
SATZ = {k: v for k, v in _z['S'].items() if k != 'ohneusa'}; WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{NA}/voice/worte.json', encoding='utf-8'))]
SR = 48000; N = round(_z['L'] * SR); L = N / SR; assert N == 3037091, 'die Länge hat sich geändert'
if '--zeiten' in sys.argv:
    for t, n, v, was in ZEITEN: print(f"  {'vorläufig' if any(n == o[1] for o in OFFEN) else 'aus dem Film':12s} {t}.{n:26s} {json.dumps(T[n])[:90]:92s} {was}")
    sys.exit()
dauer = lambda w: w[1] - w[0]; mitte = lambda w: (w[0] + w[1]) / 2
weich = lambda u: 4 * u * (1 - u)          # Tempo einer weichen Bewegung über ihre Dauer (0 … 1)
# Am Bild nachgemessen (Einzelbilder und Abstand der Modelle zur Kamera, 26.12.2026): Wo ein Name den Beginn einer weichen Bewegung oder nur ungefähr den Augenblick nennt, steht hier, wann man den Schlag sieht
def lauf_zeit(w, weg, ganz=3.2): return w[0] + dauer(w) * float(np.interp(weg / ganz, [0, .08, .90, 1], [0, .12, .80, 1]))          # Träger der Flagge: Zeit, zu der er „weg“ Meter gegangen ist (Kurve laufU in teil_b.js)
AUGE = Zeiten(
    los=T.schreibenLos + .08,          # die Hand öffnet sich
    saal=[mitte(T.saalLichtAus) + .02, T.saalLichtAus[1] - .02],          # das Licht fällt sichtbar ab 9,28, dunkel ist es bei 9,40
    stoff=mitte(T.stoffGenommen) + .04,          # der Stoff liegt im Arm
    lichtkalt=mitte(T.leererMast), alarm=T.alarmJetsNah - .34, alarm2=T.wischFlagge + .17,          # Jets am dichtesten über der Kamera (5,4 m); hinter dem Wischer ziehen sie quer durchs Bild
    schritte=[lauf_zeit(T.flagge_wird_gebracht, .72 * i) for i in (1, 2, 3, 4)],          # alle 0,72 m setzt ein Fuß auf
    entrollt=T.euroHoch[0] + .30 * dauer(T.euroHoch), tuer=T.heli_tuer_zu[1] - .015,          # beide Flaggen klappen auf; die Tür ist zu
    klotz=[T.kloetze_rutschen[0] + u * dauer(T.kloetze_rutschen) for u in (.593, .72)],          # die Klötze werden weich langsamer und stehen schon hier
    hand=T.brief_in_der_hand - .03, heim=T.normales_tempo - .45)          # im Rücklauf: Schreiben in der Hand; Jets rückwärts dicht über der Kamera

# ==== Werkzeuge ====
def stueck(name, a=0., d=None):
    """Ausschnitt a … a + d (Sekunden) einer Aufnahme als Stereo; was außerhalb der Datei liegt, ist still"""
    f = Q.get(name, name)
    if not os.path.exists(f): sys.exit(f'Aufnahme fehlt: {name} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs get <ID> <ordner>, dann nach 48 kHz Stereo wandeln)')
    try:          # gewöhnliche WAV-Dateien ohne Umweg lesen, nur den gebrauchten Ausschnitt
        with wave.open(f) as w:
            n = w.getnframes(); c, b = w.getnchannels(), w.getsampwidth(); i = int(round(a * SR)); m = n - i if d is None else int(round(d * SR)); v = max(0, i); e = min(n, i + m); y = np.zeros((max(m, 0), 2), np.float32)
            if e <= v: return y
            if b in (2, 3) and w.getframerate() == SR:
                w.setpos(v); r = np.frombuffer(w.readframes(e - v), np.uint8).reshape(-1, b); x = (np.frombuffer(np.hstack([np.zeros((len(r), 4 - b), np.uint8), r]).tobytes(), '<i4') / 2 ** 31).reshape(-1, c).astype(np.float32); y[v - i:v - i + len(x)] = x if c == 2 else x[:, :1]; return y
    except (wave.Error, EOFError): pass          # FLAC oder WAV mit Gleitkommawerten
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); i = int(round(a * SR)); return x[max(0, i):] if d is None else x[max(0, i):i + int(round(d * SR))]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (np.asarray(p) + 1) * np.pi / 4; return x * np.stack([np.cos(w), np.sin(w)], -1) * 1.414          # Balance, fest oder als Verlauf je Sample
def glatt(y, w): n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n          # gleitendes Mittel über w Sekunden
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9))
T3 = lambda x: np.concatenate([x, x, x]); RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): unverändert, nur Pegel ====
vo = stueck(f'{NA}/voice/stimme.flac').astype(float); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
SPUR = {'alle': np.zeros((N, 2)), 'dafuer': np.zeros((N, 2)), 'dagegen': np.zeros((N, 2))}; WOHIN = 'alle'; PLAN = []; SITZ = []; VOR = 3.
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
gipfel = lambda x: int(np.argmax(rms(x, .06))) / SR          # lauteste Stelle eines Schwungs
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) oder flug(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stellen neben t, an denen ein Schlag sitzen muss (nur Prüfung)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=3., nach=5.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel + (DANACH if SATZ['frage'][1] < t < L - 1 else EINSTIEG), was, x, sitz if sitz is None or isinstance(sitz, list) else [sitz], tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def dazu(k, name, x, at, db, tief=False, dicht=0.):
        pad = np.zeros((2400, 2)); m = lambda x: rms((lambda y: y if tief else band(y, 200, 14000))(np.concatenate([pad, x, pad])), .05).max() + 1e-9
        if dicht: g = dicht * m(x); x = np.tanh(x / g) * g
        x = x * 10 ** (db / 20) / m(x); i = int(round((VOR + at) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, mitte=False, satt=0., tief=False, p=0., vor=.02, zug=None, dicht=0., rueck=False):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = [(Zeit, Pegel)], auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), mitte = die lauteste Stelle sitzt auf at,
        satt = Obertöne der Tiefe für kleine Lautsprecher, zug = (Seite am Anfang, am Ende), dicht = Spitzen auf das so Vielfache des 50-ms-Pegels runden, rueck = rückwärts (at = Ende, wenn auf)"""
        x = stueck(name, max(0, a), d).astype(float); x = x[::-1] if rueck else x; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (32 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        if auf and rueck: x = x[:len(x) - int(anschlag(x[::-1]) * SR)]; v = len(x) / SR
        else: v = anschlag(x) if auf else gipfel(x) if mitte else 0.
        if auf and not rueck and v > vor: x = x[int((v - vor) * SR):]; v = vor
        x = fade(pan(x, np.clip(np.linspace(*zug, len(x)) if zug else .5 * k.x + p, -.7, .7)), fi, fo)
        if zu is not None: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
        k.dazu(name, x, at - v, db, tief, dicht)
    def flug(k, name, at, db, mitte, zu, r=(1.08, .92), w=.18, zug=(-.5, .5), breit=.35, f=None, h=None, dicht=0., rueck=False):
        """Etwas zieht vorbei: Die Stelle „mitte“ der Aufnahme sitzt auf at; davor läuft sie r[0]-mal, danach r[1]-mal so schnell (Dopplereffekt, Übergang w Sekunden), zu = [(Zeit neben at, Pegel)], zug = Seite vorher und nachher, rueck = Aufnahme rückwärts"""
        vor, nach = -zu[0][0], zu[-1][0]; t = np.arange(int((vor + nach) * SR)) / SR - vor; P = np.cumsum(r[1] + (r[0] - r[1]) * .5 * (1 - np.tanh(t / w))) / SR; P -= P[min(len(P) - 1, int(vor * SR))]
        q = (stueck(name, mitte - P[-1], P[-1] - P[0] + .01)[::-1] if rueck else stueck(name, mitte + P[0], P[-1] - P[0] + .01)).astype(float); i = (P - P[0]) * SR; x = np.stack([np.interp(i, np.arange(len(q)), q[:, c]) for c in (0, 1)], -1); x = lp(x, f) if f else x; x = hp(x, h or 32)
        x = pan(x, np.clip(k.x * .5 + zug[0] + (zug[1] - zug[0]) * .5 * (1 + np.tanh(t / breit)), -.75, .75)) * np.interp(t, *zip(*zu))[:, None]; k.dazu(name, fade(x, .02, .02), at - vor, db, False, dicht)
    def lauf(k, name, db, a, d, form, kraft=.6, at=0., **o): k.lage(name, at, db, a, d * o.get('r', 1.), .03, .06, zu=[(u * d, form(u) ** kraft) for u in np.linspace(0, 1, 60)], **o)          # Reiben, Rollen oder Surren, das so laut ist, wie die Bewegung schnell ist
    def __exit__(k, *a):
        if a[0] or not k.n: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]; g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(SPUR[WOHIN], y, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(k.n)) + '`', k.p, k.was)); SITZ.extend(((k.t + q) % L, k.was) for q in k.sitz or [])

# ==== Wiederkehrende Klänge ====
STIEFEL = [('stiefel2', q) for q in (1.20, 3.20, 6.80, 9.15, 10.98)] + [('stiefel3', q) for q in (7.22, 1.19, 5.02, 9.32)]; GANG = (4.06, 4.65, 5.23, 5.80, 6.41, 6.98, 7.57); ZUF = np.random.default_rng(32)
def stiefel(t, was, db, zahl=1, x=0., r=1., streu=.014, sitz=0., weite=.5, lang=.13):          # Hacken zusammen: mehrere echte Tritte, um wenige Millisekunden versetzt und im Raum verteilt, dazu ein tiefer Tritt als Körper
    with Klang(t, db, was, x, sitz, 3.) as k:
        for i in range(zahl): n, a = STIEFEL[(i * 4 + int(t * 10)) % len(STIEFEL)]; k.lage(n, 0. if i == 0 else float(ZUF.uniform(-.3, 1.) * streu), -1.2 * i / max(1, zahl - 1), a, lang, .002, .05, r * (1 + .05 * float(ZUF.uniform(-1, 1))), h=90, f=6500, auf=True, vor=.004, p=0. if i == 0 else weite * (i / zahl) * (-1) ** i)
        k.lage('stiefel1', 0., -3., 0., .30, .002, .15, .95, tief=True, auf=True, vor=.004, satt=.5)
def schritt(t, was, db, i=0, x=0., r=1.):          # einzelner Schritt auf dem nassen Stein
    with Klang(t, db, was, x, 0., 2.) as k: k.lage('stiefelgang1', 0., 0., GANG[i % 7], .24, .003, .10, r, h=80, f=5000, auf=True, vor=.006); k.lage('stiefelnass1', .004, -7., (1.03, 2.83, 3.45, 4.05)[i % 4], .16, .003, .08, r, h=700, f=8000, auf=True, vor=.004)
def schlag(t, was, db, x=0., a=.28, d=.45, r=1., name='flagge6', sitz=None):          # schweres Flaggentuch schlägt um
    with Klang(t, db, was, x, sitz, 3.) as k: k.lage(name, 0., 0., a, d, .02, .22, r, h=80, f=7000, auf=True, vor=.07)
def leine(t, was, db, x=0., r=1., a=6.51, d=.42):          # Karabiner und Leine schlagen an den Mast
    with Klang(t, db, was, x, 0., 0.) as k: k.lage('mastseil1', 0., 0., a, d, .002, .25, r, h=300, f=7500, auf=True, vor=.004)
def schalter(t, was, db, x=0., r=.8, n=0, lang=.30, sitz=0.):          # großer Schalter mit Körper
    with Klang(t, db, was, x, sitz, 2.) as k: k.lage('schalter4', 0., 0., (7.28, 2.74, 5.60, 1.44, 4.32)[n % 5], lang, .002, .16, r, h=70, f=7000, auf=True, vor=.004)
def wisch(t, was, db, art='luft', zug=(-.5, .5), r=1.):          # etwas streicht dicht an der Kamera vorbei, die lauteste Stelle sitzt auf t
    na, a, d, f = {'luft': ('zisch1', .55, 1.75, 5000), 'boe': ('boe1', .25, 1.75, 4000), 'tuch': ('stoff8', 1.95, 1.15, 6500), 'tuch2': ('stoff9', .82, .88, 6500), 'papier': ('papierluft', 4.20, .80, 7000), 'wolke': ('boe1', .10, 2.3, 1800)}[art]
    with Klang(t, db, was, 0., None, 3.) as k: k.lage(na, 0., 0., a, d, .2, .3, r, h=70, f=f, mitte=True, zug=zug)
def klick(t, was, db, x=0., r=1., n=0):          # kleines Relais
    with Klang(t, db, was, x, 0., 0.) as k: k.lage('klick1', 0., 0., (3.82, 1.07, 1.94, 2.83, .18, 6.29)[n % 6], .09, .001, .04, r, h=180, f=7000, auf=True, vor=.003); k.lage('lampe1', 0., -3., (3.77, 4.48, 5.48)[n % 3], .20, .002, .12, r, h=110, f=5000, auf=True, vor=.004)
def servo(w, was, db, x=0., r=.75, zug=None):          # Antrieb läuft an, dreht und läuft aus (Aufnahme 7,0 bis 12,8 s: Anlauf, gleichmäßig, Auslauf)
    d = dauer(w); an = min(.45 * d, .55); aus = min(.55 * d, .95)
    with Klang(w[0], db, was, x, None, 2., nach=d + 2) as k:
        k.lage('servo1', 0., 0., 7.02, (d - aus + .12) * r, .02, .12, r, h=70, f=3200, zug=zug); k.lage('servo1', d - aus, 0., 11.05, (aus + .10) * r, .12, .10, r, h=70, f=3200, zug=zug); k.lauf('turm1', -6., 21.2, d, weich, h=90, f=4500)
def panzerlauf(t, was, db, zu, mi=42.4, zug=(-.4, .4), r=(1.05, .95), x=0., tief=5., name='pzvorbei1', halt=None):          # Motor und Ketten, lauteste Stelle bei t; halt = Augenblick neben t, in dem er steht: Dann schweigen die Ketten
    zk = zu if halt is None else [q for q in zu if q[0] < halt] + [(halt, .6 * float(np.interp(halt, *zip(*zu)))), (halt + .10, 0)]
    with Klang(t, db, was, x, None, tief, nach=zu[-1][0] + 1.) as k: k.flug(name, 0., 0., mi, zu, r, .3, zug, .5, h=36, f=9000); k.flug('pzkette2', 0., -4., 10.7, zk, r, .3, zug, .5, h=45, f=6000)
def leerlauf(a, b, db, x=0.):          # Der Panzer steht mit laufendem Motor
    with Klang(a, db, 'Der Motor läuft im Leerlauf', x, None, 8., nach=b - a + 1) as k: k.lage('pzleer1', 0., 0., 10., b - a, .4, .5, 1.05, h=36, f=2500, satt=.25)
def bremse(t, was, db, x=0., r=.85, vor=.42):          # Ketten bremsen: das Quietschen aus der Aufnahme eines Schützenpanzers, dann das Nachgeben der Federung
    with Klang(t, db, was, x, 0., 4.) as k:
        k.lage('pzkette1', -vor, -5., 38.36, .62 * r, .10, .10, r, h=420, f=5000); k.lage('feder2', 0., 0., 2.40, .62, .004, .30, .72, h=70, f=5200, auf=True, vor=.006); k.lage('dumpf1', 0., 1., 1.68, .45, .004, .28, .85, tief=True, auf=True, vor=.01, satt=.5); k.lage('feder2', .34, -7., 1.88, .40, .01, .22, .78, h=80, f=4500)

# ==== 1 Hook: Vier Jets donnern über Masten und Kamera, durch die Wolke, über dem Wolkenmeer bricht der deutsche aus und fegt an der Linse vorbei ====
t = T.jetsUeberKopf; a0, a1 = T.sogReisst
with Klang(t, -1.5, 'Vier Jets donnern über Masten und Kamera hinweg (schon am Ende des Films zu hören)', 0., None, 4.5) as k:
    k.flug('jetnah1', 0., 0., 1.25, [(-1.25, .02), (-.9, .10), (-.5, .30), (-.15, .75), (.04, 1.), (.30, .70), (.55, .36), (1.0, .14), (1.8, 0)], (1.10, .84), .16, (-.25, .25))
    k.flug('jetnah7', .06, -2., 3.15, [(-2.6, 0), (-1.6, .10), (-.9, .22), (-.3, .55), (.05, 1.), (.30, .62), (.55, .30), (1.0, .12), (1.7, 0)], (1.10, .86), .18, (.35, -.35))
    k.flug('jetnah3', .14, -4., 1.80, [(-1.2, 0), (-.4, .35), (.02, 1.), (.4, .4), (1.0, 0)], (1.08, .88), .14, (-.5, .1), h=300)
    k.lage('boe1', .10, 0., .25, 1.7, .10, .5, 1., f=1200, tief=True, mitte=True, satt=.4)
schlag(a0 + .12, 'Die deutsche Flagge schlägt im Sog um', -4.5, .25, .70, .60, .92, 'decke1', 0.); schlag(a0 + .27, 'Alle Flaggen schlagen um', -4., -.3, .30, .36, .95, sitz=0.)
with Klang(a0, -7., 'Gischt fegt über den nassen Stein', 0., None, 0.) as k: d = T.schnittHimmel - a0 - .06; k.lage('gischt2', 0., 0., 3.36, d, .03, .3, 1., h=900, f=11000, zug=(-.6, .6), zu=[(0, .5), (.25, 1.), (.55 * d, .55), (d, 0)]); k.lage('gischt3', .05, -4., 9.6, d, .10, .3, 1., h=1500, f=12000, zug=(-.3, .7), zu=[(0, .3), (.35, 1.), (d, 0)])
wisch(mitte(T.wolkeEins) + .06, 'Die Kamera reißt durch die Wolke', -9., 'wolke', (-.2, .2), 1.1)
w = [T.schnittHimmel, T.jetBrichtAus[0]]; h = .5 * dauer(w)
with Klang(mitte(w), -13., 'Vier Jets ziehen in der Raute über das Wolkenmeer', 0., None, 4.5) as k: k.flug('jetnah5', 0., 0., 3.0, [(-h, 0), (.2 - h, .9), (h, 1.), (h + .5, 0)], (1., 1.), .3, (-.15, .15), h=50, f=6000)
t, W1 = T.jetBrichtAus[0], T.wischJet
with Klang(t, -6.5, 'Der deutsche Jet kippt aus der Raute', .2, 0., 4.5) as k:
    k.flug('jetzug2', 0., 0., 11.62, [(-.10, 0), (.015, 1.), (.25, .80), (.6, .45), (1.0, .25), (1.5, 0)], (1.04, .95), .45, (.3, .1), .5); k.lage('dumpf1', 0., 1., 1.68, .45, .003, .3, .8, tief=True, auf=True, vor=.008, satt=.5)
with Klang(W1, -2.5, '„austritt“: Er fegt dicht an der Linse vorbei, dahinter steht der deutsche Mast', 0., None, 4.5) as k:
    k.flug('jetnah9', 0., 0., 2.98, [(-1.0, 0), (-.7, .10), (-.35, .30), (-.12, .72), (.01, 1.), (.14, .66), (.35, .34), (.8, .12), (1.5, 0)], (1.16, .80), .09, (-.15, .55), .12); k.flug('jetnah3', .02, -3., 1.80, [(-.5, 0), (-.15, .5), (.01, 1.), (.15, .5), (.6, .12), (1.0, 0)], (1.14, .82), .08, (-.2, .6), .10, h=300)
    k.lage('boe1', .04, 0., .25, 1.5, .10, .5, 1., f=1200, tief=True, mitte=True, satt=.4)
schlag(W1 + .08, 'Die deutsche Flagge schlägt hinter ihm um', -6., .15, .70, .60, .95, 'decke1', 0.)

# ==== 2 Das Schreiben: loslassen, fliegen, greifen ====
with Klang(AUGE.los, -9., 'Die Hand lässt das Schreiben los, der Sog reißt es mit', 0., 0., 2.) as k: k.lage('papiergriff2', 0., 0., .02, .34, .002, .12, 1.05, h=140, f=9000, auf=True, vor=.004); k.lage('papierflug1', .05, -4., 9.94, .50, .02, .2, 1., h=250, f=8000)
b0, b1 = T.briefFlug; d = b1 - b0
with Klang(b0 + .12, -13., 'Das Schreiben flattert dicht vor der Kamera', 0., None, 0.) as k: d -= .12; k.lage('papierflug1', 0., 0., 9.2, d * 1.05, .15, .15, 1.05, h=220, f=8000, zug=(-.3, .3), dicht=5., zu=[(0, .5), (.2 * d, 1.), (.7 * d, .8), (d, 1.)]); k.lage('hoehenwind1', 0., -3., 20., d * 1.25, .3, .15, 1.25, h=150, f=3000, zug=(.3, -.3), zu=[(0, .3), (.4 * d, .8), (d, 1.)])
for t, s in ((T.briefVorbei[0] + .05, 1), (T.briefVorbei[3], -1)): wisch(t, 'Ein Posten huscht dicht am Schreiben vorbei', -14.5, 'luft', (.1 * s, .7 * s), 1.35)
with Klang(T.briefGegriffen, -6.5, 'Die zweite Hand greift das Schreiben aus der Luft („genügen“)', .1, 0., 3.) as k: k.lage('papiergriff1', 0., 0., .115, .26, .002, .10, .95, h=110, f=10000, auf=True, vor=.004); k.lage('papiergriff3', .015, -4., 6.33, .30, .003, .15, 1., h=200, f=8000, auf=True, vor=.004); k.lage('tuchgriff1', 0., -3., 7.95, .26, .003, .14, 1., h=70, f=3500, auf=True, vor=.004, satt=.3)
wisch(T.wischBriefEins, 'Das Schreiben streicht dicht an der Linse vorbei', -12., 'papier', (-.5, .4), .9)

# ==== 3 Bundestag: Im Plenarsaal gehen die Lichter aus, der Schalter hallt im großen Raum ====
w = T.reichstagFlug; d = dauer(w) - .3
with Klang(w[0] + .3, -19., 'Die Kamera zieht um die Kuppel', 0., None, 0.) as k: k.lauf('hoehenwind1', 0., 40., d, weich, .8, r=1.15, h=140, f=2500, zug=(-.5, .5))
for i, (t, db) in enumerate(((AUGE.saal[0], -8.5), (AUGE.saal[1], -10.5))):
    with Klang(t, db, ('Im Plenarsaal gehen die Lichter aus („abstimmen“)', 'Die zweite Reihe geht aus')[i], (-.2, .3)[i], 0., 3.) as k: k.lage('schalter3', 0., 0., .05, .9, .002, .5, (.82, .74)[i], h=90, f=7000, auf=True, vor=.004); k.lage(('schalter1', 'schalter2')[i], 0., -3., 0., 1.5, .002, 1., .95, h=45, f=2500, auf=True, vor=.02, satt=.3)
wisch(T.wischBriefZwei, 'Das Schreiben streicht wieder vorbei', -13., 'papier', (.5, -.4), .85)

# ==== 4 Zeitraffer: Mit jedem gezeigten Jahr treten mehr Stiefel auf den Stein, am Ende der gemeinsame Gruß ====
JAHR = {int(j): z for j, z in T.jahre}; da = T.postenDa
with Klang(JAHR[1949] - .05, -18.5, 'Die Flaggen gehen hoch', 0., None, 0.) as k: d = JAHR[2024] - JAHR[1949] + .45; k.lage('flagge1', 0., 0., 7.4, d, .3, .4, 1., h=160, f=6000, zug=(-.4, .4), zu=[(0, .4), (.6 * d, 1.), (d, .3)])
for j, zahl, db, x in ((1949, 7, -10., 0.), (1952, 2, -14., -.4), (1955, 1, -13., .1), (1982, 1, -14., .5), (1999, 3, -13., -.5), (2004, 6, -11.5, .3), (2024, 3, -12., -.2)): stiefel(JAHR[j] + da, f'{j}: ' + ('Zwölf Gründer stehen an ihren Masten' if j == 1949 else 'Deutschland tritt an' if j == 1955 else 'Neue Mitglieder treten an ihre Masten'), db, zahl, x, 1. + .02 * (zahl < 3), .018)
schalter(T.fahrzeugLichtAn + .04, 'Die Fahrzeuge im Außenring schalten ihre Lichter ein', -12.5, 0., .62, 0, .5)
g0, g1 = T.gruss
with Klang(g1, -7.5, 'Alle 32 salutieren gleichzeitig („ausgetreten“)', 0., 0., 2.) as k:
    for i, (n, a, d) in enumerate((('armwurf1', .02, .30), ('armwurf2', .62, .34), ('armwurf2', 1.24, .30), ('armwurf1', .98, .34))): k.lage(n, -.075 + .012 * i, -4. - i, a, d, .02, .08, .92 + .04 * i, h=150, f=7000, mitte=True, p=(-.4, .4, -.15, .2)[i])
    for i, a in enumerate((7.95, 2.66, 11.26, 7.95)): k.lage('tuchgriff1', .006 * i, -1. - i, a, .22, .002, .10, 1.1 - .06 * i, h=110, f=7000, auf=True, vor=.004, p=(0., -.4, .4, .2)[i])

# ==== 5 Der Panzer rollt auf das Zifferblatt, der Turm dreht einmal herum und rastet ein ====
t = T.panzerSteht; d = dauer(T.panzerRollt)
panzerlauf(t, 'Der deutsche Panzer rollt auf das Zifferblatt', -12., [(-d, 0), (-.6 * d, .30), (-.35, 1.), (-.05, .55), (.35, 0)], 42.6, (-.4, -.05), (1.02, .92), halt=0.)
bremse(t, 'Er bremst und nickt', -11.5, 0., .85)
leerlauf(t, T.kameraFaellt[1], -20.)
servo(T.turmDreht, 'Der Turm dreht einmal ganz herum', -14., 0., .72, (-.4, .4))
with Klang(T.turmRastet, -6.5, 'Der Turm rastet auf der 12 ein („Mitglied“)', 0., 0., 4.) as k: k.lage('rast1', 0., 0., 2.285, .60, .002, .3, .80, h=60, f=6000, auf=True, vor=.004); k.lage('rast2', 0., -4., 7.28, .70, .002, .4, .72, h=80, f=6000, auf=True, vor=.004); k.lage('dumpf1', 0., 1., 1.68, .45, .003, .28, .85, tief=True, auf=True, vor=.008, satt=.5)
wisch(T.kameraFaellt[0] + .55 * dauer(T.kameraFaellt), 'Die Kamera fällt zum deutschen Mast', -13., 'boe', (.3, -.2), 1.05)

# ==== 6 Die Flagge wird Hand über Hand eingeholt, das goldene Band reißt auf ====
ZG = T.leineZuege
for i, t in enumerate(ZG):
    with Klang(t, -12. - .3 * i, f'Zug {i + 1} an der Leine', (-.2, .2)[i % 2], None, 2.) as k: d = (ZG[i + 1] - t if i + 1 < len(ZG) else .29) * .9; k.lauf('segelseil3', 0., 5.05 + .32 * i, d, weich, .7, h=260, f=6500, r=1. - .03 * (i % 2)); k.lauf('segelseil4', -6., 6.2 + .3 * i, d, weich, .7, h=200, f=5000)
leine(ZG[0] + .02, 'Die Leine löst sich', -11., -.2, .95, 5.79, .40); leine(ZG[3] + .02, 'Der Karabiner schlägt an den Mast', -14., -.1, 1.02)
with Klang(AUGE.stoff, -11., 'Die Soldaten nehmen den Stoff in die Arme', .1, None, 3.) as k: k.lage('tuchgriff1', 0., 0., .60, .55, .05, .2, .85, h=80, f=6000, mitte=True); k.lage('tuchgriff2', .12, -4., .38, .60, .08, .25, .85, h=100, f=6000, mitte=True)
with Klang(T.bandReisst[0] + .08, -9., 'Das goldene Band reißt bei Deutschland auf („weg“)', 0., 0., 3.) as k: k.lage('karabiner3', 0., -3., 2.69, .35, .001, .2, .62, h=300, f=8000, auf=True, vor=.003); k.lage('rast1', 0., 0., 2.285, .35, .002, .2, 1.05, h=100, f=6000, auf=True, vor=.004); k.lage('dumpf1', 0., -1., 3.08, .35, .004, .22, .9, tief=True, auf=True, vor=.01, satt=.4)
klick(T.bandSchliesst[1], 'Es schließt sich an Deutschland vorbei', -14., .1, .8, 2)

# ==== 7 Angriff auf einen: Ein Mast glüht, reihum richten sich die Fahrzeuge aus, zwei Jets steigen auf ====
with Klang(T.mastGluehtRot, -8., 'Ein Mast glüht rot auf („einen“)', .3, 0., 4.) as k: k.lage('schalter4', 0., 0., 7.28, .30, .002, .16, .60, h=60, f=6000, auf=True, vor=.004); k.lage('schein2', 0., -4., 6.44, .9, .002, .6, .85, h=45, f=3000, auf=True, vor=.004)
FR, rd = T.fahrzeugeRichten, T.fahrzeugRichtDauer; f0, f1 = min(FR), min(max(FR) + rd, T.wischFlagge)
servo([f0, f1], 'Reihum richten sich alle Türme aus', -13.5, 0., .86, (-.5, .5))
with Klang(FR[-2], -14.5, 'Die Startbehälter richten sich auf', .3, None, 2.) as k: d = FR[-1] + rd - FR[-2]; k.lage('hydr2', 0., 0., .45, d * .8, .06, .10, .80, h=120, f=4000); k.lage('hydr1', 0., -5., .02, .4, .002, .2, .7, h=80, f=3500)
for i, t in enumerate((sorted(FR)[0], sorted(FR)[2])): schalter(t + .02, 'Scheinwerfer im Außenring flammen auf', -12., (.35, .1)[i], (.62, .58)[i], i)
schalter(AUGE.lichtkalt, 'Kaltes Licht fällt auf den leeren deutschen Mast', -8.5, -.15, .66, 1, .45)
with Klang(AUGE.alarm, -2.5, 'Alarmstart: Zwei Jets steigen dicht über die Kamera („alle“)', 0., None, 4.5) as k:
    k.flug('jetnah9', 0., 0., 2.05, [(-.60, 0), (-.30, .25), (-.08, .75), (.02, 1.), (.15, .66), (.35, .42), (.70, .22), (1.4, 0)], (1.12, .84), .11, (-.2, .4)); k.flug('jetnah5', -.07, -2., 2.35, [(-.6, 0), (-.3, .25), (.02, 1.), (.3, .55), (.7, .22), (1.2, 0)], (1.10, .86), .12, (.1, .6))
schlag(T.wischFlagge - .05, 'Eine Flagge schlägt durchs Bild', -7., -.2, .30, .40, .9)
with Klang(AUGE.alarm2, -6.5, 'Die zwei Jets ziehen über dem Europaplatz davon', 0., None, 4.) as k: k.flug('jetnah8', 0., 0., 3.60, [(-.17, 0), (0, 1.), (.25, .68), (.6, .28), (1.2, 0)], (1.02, .90), .3, (.2, -.6), .3, f=8000)

# ==== 8 EU: zwei Flaggen steigen, sechs Soldaten treten vor, das blaue Band wird eingehakt ====
for i, t in enumerate(AUGE.schritte): schritt(t, 'Ein Soldat trägt die deutsche Flagge zum Europaplatz', -12. - .5 * i, i, (0., .08, .14, .2)[i])
w = T.euroHoch; d = dauer(w)
with Klang(w[0], -14., 'Europaflagge und deutsche Flagge werden gehisst', -.1, None, 2., nach=d + 1) as k: k.lauf('segelseil3', 0., 5.05, d, weich, h=300, f=6500, zug=(-.3, .1)); k.lauf('rolle2', -6., 7.72, d, weich, h=200, f=5000, zug=(.2, .2))
schlag(AUGE.entrollt, 'Beide Flaggen klappen auf', -11., -.3, .70, .60, 1.02, 'decke1')
for i, x in ((1, -.4), (3, .35), (5, -.1)): stiefel(T.euReiheTrittVor[i] + T.euReiheDauer, 'Sechs Soldaten treten vor und schließen die Hacken', -14.5 + .5 * i, 2, x, 1.04 - .02 * i, .012, weite=.2, lang=.10)
w = T.band_laeuft_durch
with Klang(w[0], -17., 'Das blaue Band läuft durch die Hände', 0., None, 0.) as k: k.lauf('tuchgriff2', 0., .1, dauer(w), weich, .5, h=300, f=7000, zug=(-.5, .5))
with Klang(T.band_hakt_ein, -8.5, 'Das blaue Band wird zugehakt („EU“)', .1, 0., 2.) as k: k.lage('karabiner1', 0., 0., .72, .17, .001, .08, .80, h=180, f=7000, auf=True, vor=.003, dicht=3.); k.lage('rast1', 0., -3., 4.15, .30, .002, .18, .95, h=100, f=5000, auf=True, vor=.004)

# ==== 9 Die Tür des Hubschraubers fällt zu, er hebt ab und nimmt die Kamera mit zum Flugplatz ====
with Klang(AUGE.tuer, -9., 'Die Schiebetür fällt hinter dem US-Soldaten zu', .05, 0., 3.) as k: k.lage('rast2', 0., 0., 7.28, .45, .002, .25, .82, h=80, f=6000, auf=True, vor=.004); k.lage('dumpf1', 0., 0., 1.68, .4, .003, .25, .9, tief=True, auf=True, vor=.008, satt=.5)
t = T.rotorwind_trifft_flaggen; d = T.wischer_himmel - t
with Klang(t, -16., 'Der Rotorwind peitscht das Wasser auf', .2, None, 0.) as k: k.lage('gischt2', 0., 0., 3.36, d, .1, .25, 1., h=900, f=10000, zu=[(0, .1), (.3 * d, .8), (.75 * d, 1.), (d, .2)])
H = T.heli_ueber_uns; R0, R1, R2, RS, RH = T.heli_rotor[0] - H, T.rotorwind_trifft_flaggen - H, T.heli_hebt_ab - H, T.wischer_himmel - H, T.heli_kommt_von_hinten - H
with Klang(H, -7., 'Der Hubschrauber kommt ins Bild, hebt ab und fliegt über den Flugplatz davon', 0., None, 5., nach=5.) as k:
    zu = [(R0, 0), (.5 * (R0 + R1), .06), (R1 - .1, .16), (R1 + .2, .34), (R2, .50), (R2 + .35, .80), (-.10, 1.), (RS + .06, .95), (RH - .1, .72), (RH + .3, .50), (RH + .7, .27), (RH + 1.2, .14), (RH + 1.9, .06), (RH + 2.8, 0)]
    k.flug('heli3', 0., 0., 72.0, zu, (.96, .88), .4, (.35, -.05), .5, h=60, f=7000); k.flug('heli5', 0., -1., 5.0, zu, (1.02, .92), .4, (.30, .35), .5, h=34, f=3500)

# ==== 10 und 11 Das Transportflugzeug rollt heran, bremst, steht und bekommt Bremsklötze, die Triebwerke laufen aus ====
H = T.transporter_nickt; w = T.triebwerke_laufen_aus; d = H - T.transporter_rollt_heran[0]; n = w[1] - H; B = T.transporter_bremst[0] - H
with Klang(H, -11., 'Das Transportflugzeug rollt auf die Kamera zu, dann laufen die Triebwerke aus', 0., None, 5., nach=n + 1) as k:
    zu = [(-d, .06), (.5 * (B - d), .35), (B, .9), (.5 * B, 1.), (0, .72), (.3 * n, .40), (.7 * n, .14), (n, 0)]; k.flug('frachter2', 0., 0., 10.6, zu, (1.03, .78), .8, (0., .25), .8, h=36, f=8000); k.flug('frachter4', 0., -4., 14., zu, (.95, .70), .9, (0., .1), .8, h=36, f=5000)
with Klang(H, -7.5, 'Es steht, die Federung nickt', 0., 0., 4.5) as k: k.lage('luftbremse2', 0., 0., 4.29, .55, .003, .30, .85, h=60, f=6000, auf=True, vor=.006); k.lage('feder2', .05, -4., 2.40, .60, .01, .3, .62, h=60, f=4500); k.lage('bremsquietsch1', -.34, -8., 9.38, .30, .06, .06, .80, h=400, f=4500); k.lage('dumpf1', 0., 1., 1.68, .5, .004, .3, .75, tief=True, auf=True, vor=.01, satt=.5)
w = T.kloetze_rutschen; K0, K1 = AUGE.klotz
with Klang(w[0], -13., 'Die Bremsklötze rutschen über den nassen Beton', -.2, None, 0.) as k: d = K1 - w[0]; k.lage('platteschub1', 0., 0., .30, d * 1.25, .01, .05, 1.25, h=180, f=6000, zug=(-.4, .1), zu=[(0, .8), (.25 * d, 1.), (.7 * d, .5), (d, .1)])
with Klang(K0, -7., 'Die Bremsklötze sitzen vor den Rädern', -.1, [0.], 3.) as k: k.lage('klotz2', 0., 0., .0, .45, .001, .2, .72, h=70, f=6000, auf=True, vor=.003, p=-.2); k.lage('klotz3', K1 - K0, -2., .04, .40, .001, .2, .78, h=70, f=6000, auf=True, vor=.003, p=.35)
wisch(mitte(T.unter_der_tragflaeche) + .15, 'Die Kamera taucht unter der Tragfläche durch', -13., 'luft', (-.4, .5), .72)

# ==== 12 Zwei Fristen: Die Randlichter gehen der Reihe nach an, zu hören ist jeder dritte Monat ====
w = T.lichter_laufen
for m in (3, 6, 9, 15, 18, 21): klick(w[0] + dauer(w) * m / 24, f'Randlichter: Monat {m}', -17., 0. if m < 12 else .35, .94 + .008 * m, m // 3)
for t, x, was in ((T.nato_stoppt, -.4, 'NATO: Nach einem Jahr bleibt die linke Reihe stehen'), (T.stuetzpunkte_am_ziel, .4, 'Stützpunkte: Nach zwei Jahren ist die rechte am Ziel')): schalter(t, was, -10., x, .70, 1, .30)
with Klang(T.muenze_steigt[0] + .10, -12.5, 'Eine Münze wird hochgeschnippt', .1, 0., 0.) as k: k.lage('muenzstein1', 0., 0., .0, .40, .001, .28, .62, h=500, f=9000, auf=True, vor=.003)
wisch(T.wischer_muenze, 'Sie zieht so dicht an der Linse vorbei, dass sie das Bild füllt', -8., 'luft', (.3, -.1), .8)

# ==== 13 Zehn schwere Münzen schlagen einzeln auf den nassen Stein ====
for i, t in enumerate(T.muenzeSchlag):
    r = .50 + .011 * i; x = (-.15, .2, -.05, .12)[i % 4]
    with Klang(t, (-8.5 + .15 * i) if i < 9 else -5.5, f'Münze {i + 1} schlägt auf den nassen Stein' + (' und taumelt aus („Euro“)' if i == 9 else ''), x, 0., 3.5) as k:
        k.lage('muenzstein3', 0., 0., .06, .30, .001, .16, r + .10, h=120, f=7500, auf=True, vor=.003, dicht=4.); k.lage('muenzstein2', .003, -3., .02, min(.86, dauer(T.letzte_muenze_taumelt) * r) if i == 9 else .45, .001, .25, r, h=200, f=9000, auf=True, vor=.003, dicht=4.)          # Aufschlag, dann Nachdrehen und Klappern
        k.lage('stiefel1', 0., -1., 0., .28, .002, .15, .85, tief=True, auf=True, vor=.003, satt=.6); k.lage(('pfuetze1', 'pfuetze2')[i % 2], .012, -6., (.05, .12)[i % 2], .42, .004, .22, .95 + .03 * (i % 3), h=500, f=9000, auf=True, vor=.004)

# ==== 14 Alles bebt: Der Panzer rollt ins Bild, die zehn Münzen hüpfen, dann stürzen 1.690 Münzen herab ====
HU = T.muenzenHuepfen; H = T.panzer_steht_am_stapel; w = [HU[0] - .1, H + .9]; d = dauer(w)
with Klang(w[0], -12., 'Der Boden bebt', 0., None, 11., nach=d + 1) as k: k.lage('beben1', 0., 0., 5.0, d, .25, .6, 1., f=900, h=30, satt=.5, zu=[(0, .4), (.45 * d, 1.), (.7 * d, .7), (d, 0)])
for i in (2, 4, 6):
    with Klang(HU[min(i, len(HU) - 1)], (-15., -13.5, -13.)[i // 2 - 1], 'Die zehn Münzen hüpfen und klirren', -.2, None, 0.) as k: k.lage('muenzhaufen2', 0., 0., (2.44, 6.80, 3.70)[i // 2 - 1], .20, .002, .10, .72, h=200, f=8000, auf=True, vor=.004)
d = H - T.panzer_rollt_heran[0]
panzerlauf(H, 'Der deutsche Panzer rollt ins Bild', -6.5, [(-d, 0), (-.65 * d, .16), (-.4 * d, .45), (-.45, 1.), (-.03, .55), (.40, 0)], 42.5, (.7, .3), (1.05, .92), halt=0.); leerlauf(H, T.panzer_faehrt_hinaus[0] + .3, -20., .4); bremse(H, 'Er bremst neben den Münzen und nickt', -8., .4, .82)
t = T.erste_welle_schlaegt_auf; d = T.muenzen_stuerzen[1] - t; n = dauer(T.letzte_muenzen_rollen)
with Klang(t, -5.5, '1.690 Münzen stürzen herab und häufen sich', -.15, 0., 2., nach=d + 2.5) as k:
    zu = [(0, .85), (.10, 1.), (.5 * d, .95), (.80 * d, .75), (d, .38), (d + .5 * n, .14), (d + n, 0)]; e = d + n
    k.lage('muenzhaufen2', 0., 0., 6.70, .60, .001, .30, .70, h=180, f=8000, auf=True, vor=.004); k.lage('muenzfall1', -.01, 0., 10.0, e * .62, .006, .35, .62, h=250, f=10000, zu=zu, p=-.15); k.lage('muenzhaufen2', .10, -3., 6.0, 1.30 * .7, .05, .25, .70, h=180, f=8000, p=.2); k.lage('muenzfall3', .30 * d, -2., .24, 1.15, .03, .3, .66, h=180, f=8000, p=-.3); k.lage('muenzhaufen2', .55 * d, -4., 2.0, .80, .05, .3, .66, h=180, f=8000, p=.1); k.lage('muenzhaufen1', d - .15, -7., 9.45, .55, .03, .3, .7, h=250, f=8000)
w = T.letzte_muenzen_rollen
with Klang(w[0] + .08, -13., 'Die letzten Münzen rollen aus', .1, None, 0.) as k: k.lage('muenzstein2', 0., 0., .22, (dauer(w) - .08) * .70, .02, .20, .70, h=250, f=8000, p=.2); k.lage('muenzreihe1', .20, -3., .88, .22, .002, .12, .62, h=250, f=7000, auf=True)

# ==== 15 Hinaus: ein Griff nach dem Schreiben, der Schlagbaum schwingt auf, der Panzer rollt dicht vorbei ====
w = T.brief_fliegt_zum_posten
with Klang(w[1] - .12, -14., 'Das Schreiben fliegt zum Posten', 0., None, 0.) as k: k.lage('papierluft', 0., 0., 4.20, .75, .15, .1, 1., h=200, f=7000, mitte=True, zug=(.4, -.2)); k.lage('papierflug1', -.40, -3., 9.9, .45, .1, .06, 1.1, h=250, f=8000)
with Klang(T.posten_greift_brief, -9., 'Er greift es', -.2, 0., 3.) as k: k.lage('papiergriff1', 0., 0., .115, .26, .002, .10, 1.05, h=130, f=9000, auf=True, vor=.004); k.lage('tuchgriff1', 0., -6., 7.95, .2, .003, .1, 1.1, h=100, f=3500, auf=True, vor=.004)
def baum(w, was, db, x=0.):          # der Antrieb zieht den Schlagbaum hoch, oben setzt er weich auf
    d = dauer(w)
    with Klang(w[0], db, was, x, 0., 2.) as k: k.lage('hydr1', 0., 0., .02, .16, .002, .06, .80, h=80, f=5000, auf=True, vor=.004); k.lauf('hydr1', -4., 1.0, d, weich, .5, r=.92, h=120, f=4500); k.lage('rast1', d, -4., 2.285, .4, .002, .22, .9, h=80, f=5000, auf=True, vor=.004)
baum(T.balken_schwingt_auf, 'Der Schlagbaum schwingt auf', -11., -.2)
t = T.wischer_panzer; d = t - T.panzer_faehrt_hinaus[0]
panzerlauf(t - .02, 'Der Panzer rollt so dicht vorbei, dass er das Bild füllt', -5., [(-d, .10), (-.6 * d, .28), (-.8, .42), (-.25, .85), (0, 1.), (.22, .55), (.6, .18), (1.1, 0)], 42.4, (-.35, .45), (1.10, .88), tief=6.)

# ==== 16 Zurück: Der Schlagbaum fällt, der Panzer bremst, 31 Hände, 31 Lampen ====
t = T.balken_schlaegt_auf
with Klang(t, -6., 'Der Schlagbaum schlägt in die Gabel', 0., 0., 4.5) as k: k.lage('zisch1', -.10, -11., 1.0, .55, .1, .08, 1.3, h=200, f=5000, mitte=True); k.lage('balken4', 0., 0., 4.20, 1.1, .001, .7, .72, h=60, f=7000, auf=True, vor=.003, dicht=4.); k.lage('balken1', .0, -3., 4.10, .60, .001, .35, .80, h=80, f=6000, auf=True, vor=.003, dicht=4.); k.lage('dumpf1', 0., 1., 1.68, .45, .003, .28, .8, tief=True, auf=True, vor=.008, satt=.5); k.lage('balken3', .16, -10., .63, .5, .004, .3, .9, h=300, f=6000)
w = T.panzer_bremst_vor_balken; d = dauer(w)
panzerlauf(w[1] - .10, 'Der gewendete Panzer rollt heran', -11., [(-d, .55), (-.4 * d, 1.), (-.05, .7), (.12, .45), (.50, 0)], 42.6, (.3, 0.), (1.0, .85), halt=.10); leerlauf(w[1], T.panzer_rollt_an + .2, -21., -.4); bremse(T.panzer_nickt_davor, 'Er bremst vor dem Schlagbaum und nickt', -9.5, 0., .9)
LA = T.lampen_gruen
for i, q in enumerate((0, 5, 10, 15, 20, 25, len(LA) - 1)): klick(LA[q], f'Lampe {q + 1} von 31', -15.5 + .55 * i, (-.4, -.3, -.15, 0., .15, .3, .4)[i], .92 + .025 * i, i)
with Klang(LA[0] - .1, -19., 'Reihum heben dreißig Soldaten die Hand', 0., None, 0., nach=4) as k: d = LA[-1] - LA[0] + .2; k.lage('tuchgriff2', 0., 0., .1, min(1.5, d), .15, .25, .95, h=200, f=6000, zug=(-.5, .5)); k.lage('uniform2', .5, -2., .45, .5, .05, .2, 1., h=300, f=6000)
with Klang(T.letzte_hand, -11., 'Der letzte hebt die Hand („Ja“)', .2, None, 0.) as k: k.lage('armwurf2', 0., 0., .62, .34, .02, .1, 1., h=150, f=7000, mitte=True)
MU_NAME = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--musik=')), 'b'); TON = {'a': (587.3, 880.), 'b': (622.3, 830.6), 'c': (587.3, 784.)}.get(MU_NAME, (622.3, 830.6))          # Glaston der 31. Lampe, gestimmt auf die Musik (A: d und a, B: es und as, C: d und g)
with Klang(T.letzte_lampe, -6., 'Die 31. Lampe geht an', .1, 0., 3.) as k:
    k.lage('schalter4', 0., 0., 7.28, .30, .002, .16, .78, h=70, f=7000, auf=True, vor=.004); k.lage('lampe1', 0., -3., 8.13, .42, .002, .25, 1., h=110, f=6000, auf=True, vor=.004)
    for i, f0 in enumerate(TON): k.lage('glas1', .01 + .012 * i, -8. - 3 * i, 1.19, .95, .003, .75, f0 / 1024.8, h=400, f=5000, auf=True, vor=.004)
baum(T.balken_geht_auf, 'Der Schlagbaum geht auf', -10., 0.)
panzerlauf(T.panzer_rollt_an + .24, 'Der Panzer fährt an', -9., [(-.26, 0), (-.04, .85), (.02, 1.), (.16, .66), (.32, .28), (.6, 0)], 42.0, (-.35, -.2), (.94, 1.02), name='pzvorbei2'); wisch(T.schnitt_himmel - .03, 'Die Kamera stößt durch die Wolken', -8., 'wolke', (-.3, .3), .9)

# ==== 17 und 18 Dafür und Dagegen: dieselben Aufnahmen auf zwei eigenen Spuren, die danach auf genau gleiche Lautheit gebracht werden ====
def aus_der_wolke(t, was): wisch(t, was, -12., 'luft', (.5, -.4), .8)
WOHIN = 'dafuer'; aus_der_wolke(T.jet_aus_der_wolke, 'Dafür: Wolkenfetzen rasen vorbei')
w = T.rolle_ganz; d = dauer(w)
with Klang(mitte(w), -13., 'Dafür: Er rollt einmal um die Längsachse', 0., None, 3.) as k: k.lage('zisch1', 0., 0., .55, 1.6 * .85, .2, .3, .85, h=90, f=5000, mitte=True, zug=(-.7, .7)); k.flug('jetnah5', 0., -2., 2.9, [(-.6 * d, 0), (0, 1.), (.6 * d, 0)], (1.05, .97), .2, (.6, -.6), .2, f=5000)
w = T.freie_kurve; d = dauer(w)
with Klang(w[0] + .35 * d, -11., 'Dafür: Er zieht eine weite, freie Kurve („freier“)', 0., None, 4.) as k: k.flug('jetnah5', 0., 0., 2.6, [(-.35 * d, 0), (0, 1.), (.35 * d, .7), (.8 * d, 0)], (1.03, .90), .4, (-.1, .6), .5, f=7000)
WOHIN = 'dagegen'; aus_der_wolke(T.jets_aus_der_wolke, 'Dagegen: Wolkenfetzen rasen vorbei')
for i, t in enumerate(T.begleiter_drehen_ab[:2]):
    with Klang(t + .22, -12., f'Dagegen: Begleiter {i + 1} dreht nach rechts ab', 0., None, 4.) as k: k.flug('jetnah5', 0., 0., (2.6, 2.9)[i], [(-.32, 0), (0, 1.), (.30, .6), (.75, 0)], (1.05, .88), .2, (.1, .65), .25, f=7000); k.lage('zisch1', 0., -5., .75, 1.1, .2, .3, 1.05, h=150, f=5000, mitte=True, zug=(.1, .7))
t = T.begleiter_drehen_ab[2]          # der dritte taucht unter dem deutschen Jet durch und ist 0,95 s nach Beginn der Kamera am nächsten
with Klang(t + .95, -12., 'Dagegen: Begleiter 3 taucht unter dem Jet hindurch nach links weg', 0., None, 4.) as k: k.flug('jetnah5', 0., 0., 3.2, [(-.80, 0), (-.50, .45), (0, 1.), (.18, .60), (.45, 0)], (1.05, .88), .15, (.6, -.65), .22, f=7000); k.lage('zisch1', 0., -5., .75, 1.1, .2, .3, 1.05, h=150, f=5000, mitte=True, zug=(.6, -.6))
WOHIN = 'alle'; t = T.schnitt_dagegen - .02
with Klang(t, -5., 'Ein fünfter Jet wischt von rechts nach links dicht an der Linse vorbei', 0., None, 4.5) as k:
    zu = [(-.42, 0), (-.18, .18), (-.06, .70), (.01, 1.), (.10, .58), (.26, .22), (.55, 0)]; k.flug('jetnah3', 0., 0., 1.80, zu, (1.16, .80), .07, (.6, -.6), .07, h=60); k.flug('jetnah1', .01, -1., 1.25, zu, (1.14, .82), .07, (.6, -.6), .07); k.lage('boe1', .02, -2., .25, 1.0, .12, .4, 1.2, f=1200, tief=True, mitte=True, satt=.4)

# ==== 19 Drinbleiben oder rausgehen: zweimal genau derselbe Klang, nur gespiegelt ====
w = T.formation_zieht_vorbei
with Klang(mitte(w) - .02, -8., 'Die Formation mit der Lücke zieht vorbei', 0., None, 4.) as k: k.flug('jetnah8', 0., 0., 3.60, [(-.55, 0), (-.18, .5), (-.01, 1.), (.07, .5), (.16, .15), (.28, 0)], (1.10, .88), .12, (-.2, -.5), .2, f=8000)
for w, s, was in ((T.neigt_sich_links, -1, 'Der Jet neigt sich zur Formation („Drinbleiben“)'), (T.neigt_sich_rechts, 1, 'Der Jet neigt sich zum freien Himmel („Rausgehen“)')):
    with Klang(mitte(w), -10.5, was, 0., None, 3.) as k: k.lage('zisch1', 0., 0., .65, 1.3, .2, .35, .9, h=90, f=5000, mitte=True, p=.45 * s); k.flug('jetnah5', 0., -3., 2.9, [(-.35, 0), (0, 1.), (.6, 0)], (1.03, .95), .2, (.3 * s, .5 * s), .3, f=5000)

# ==== 20 Rücklauf: dieselben Aufnahmen rückwärts, sie schwellen an und brechen dort ab, wo alles wieder an seinem Platz ist ====
R0 = T.ruecklauf_beginnt; J1 = T.jet_zurueck_in_die_luecke[1]
with Klang(R0, -10., 'Alles hält an und läuft rückwärts', 0., 0., 3.) as k: k.lage('rast2', 0., 0., 7.28, .4, .002, .25, .85, h=90, f=6000, auf=True, vor=.004); k.lage('dumpf1', 0., 0., 1.68, .4, .003, .25, .85, tief=True, auf=True, vor=.01, satt=.4)
with Klang(J1 + .06, -5.5, 'Rücklauf: Der Jet zieht zurück in die Lücke, alle vier schießen rückwärts an der Kamera vorbei', 0., None, 4.) as k: d = J1 + .06 - R0; k.lage('jetnah9', 0., 0., 3.05, d * 1.25, .12, .015, 1.25, h=60, f=9000, auf=True, rueck=True, zug=(.7, 0.), zu=[(0, .15), (.5 * d, .5), (.93 * d, 1.), (d, 1.)]); k.lage('ruecksog1', .02, -2., 2.6, 1.95, .3, .02, 1.6, h=60, f=6000, mitte=True)
P = T.schnitt_platz; wisch(P, 'Die Kamera stürzt durch die Wolken zurück zum Platz', -8., 'wolke', (.3, -.3), 1.1); schlag(P + .20, 'Die Flaggen fallen zurück in den Wind', -10., -.3, 1.36, .45, 1.05)
w = T.brief_fliegt_zurueck
with Klang(AUGE.hand, -9., 'Das Schreiben ist wieder in der Hand', 0., 0., 2.) as k: d = dauer(w); k.lage('papierflug1', -d, -5., 9.5, d * 1.2, .1, .02, 1.2, h=220, f=8000, rueck=True, zu=[(0, .2), (d, 1.)]); k.lage('papiergriff1', 0., 0., .115, .26, .002, .10, 1., h=120, f=9000, auf=True, vor=.004)
with Klang(AUGE.heim, -6.5, 'Rücklauf: Vier Jets fliegen rückwärts über die Kamera davon', 0., None, 4.5) as k: zu = [(-.30, 0), (-.12, .45), (0, 1.), (.10, .80), (.25, .40), (.50, 0)]; k.flug('jetnah1', 0., 0., 1.25, zu, (1.25, 1.05), .12, (-.1, .1), rueck=True); k.flug('jetnah9', .01, -3., 2.05, zu, (1.20, 1.05), .12, (.2, -.1), rueck=True)
w = T.flaggeHoch; a = max(w[0], P + .22); d = w[1] - a
with Klang(a, -15., 'Die deutsche Flagge steigt wieder an ihren Platz', -.1, None, 2.) as k: k.lage('segelseil3', 0., 0., 5.05, d * 1.15, .15, .10, 1.15, h=300, f=6500, rueck=True, zu=[(0, .5), (.6 * d, 1.), (d, .3)]); k.lage('rolle2', 0., -7., 7.75, d * 1.1, .1, .1, 1.1, h=200, f=5000, rueck=True)
leine(w[1], 'Die Flagge ist oben, die Leine schlägt an', -11., -.1, .95, 5.79, .40)

# ==== Dafür und Dagegen angleichen: gleiche Energie zwischen 200 und 8000 Hz ====
E = {n: float((band(T3(SPUR[n]), 200, 8000)[N:2 * N] ** 2).sum()) for n in ('dafuer', 'dagegen')}; ziel = (E['dafuer'] * E['dagegen']) ** .5; fx = SPUR['alle'] + sum(SPUR[n] * (ziel / E[n]) ** .5 * 10 ** ((1 if n == 'dagegen' else -1) * AUSGLEICH / 20) for n in E); print('Dafür und Dagegen angeglichen um je', round(abs(5 * np.log10(E['dafuer'] / E['dagegen'])), 2), 'dB'); SPUR.clear()

# ==== Raumton, sehr leise: Wind und fernes Flaggentuch auf dem Platz, Fahrtwind und Triebwerk über den Wolken ====
def bett(name, a, stuecke, db, h, f, ueb=1.5):
    """Aufnahme nahtlos auf den Ring legen: „stuecke“ Abschnitte mit gleich lauter Überblendung"""
    y = np.zeros((N, 2)); n = N // stuecke; v = int(ueb * SR)
    for i in range(stuecke): m = n + (N - n * stuecke if i == stuecke - 1 else 0); x = stueck(name, a + i * 1.7 * (stuecke > 1), (m + v) / SR + .001)[:m + v].astype(float); r = np.linspace(0, np.pi / 2, v)[:, None]; x[:v] *= np.sin(r); x[-v:] *= np.cos(r); ring(y, x, i * n / SR)
    y = rund(lambda q: hp(lp(q, f), h), y); return y * VREF * 10 ** (db / 20) / np.sqrt((band(y, 200, 14000) ** 2).mean())
tb = np.arange(N) / SR; huelle = lambda P: 10 ** (np.interp(tb, *zip(*P)) / 20)[:, None]; H0, H1 = T.schnitt_himmel, T.schnitt_platz; C0, C1, W1, W2, M0 = T.schnittHimmel, T.wischJet, T.wischBriefEins, T.wischBriefZwei, T.wischer_muenze
F0 = T.wischer_himmel; BE = T.muenzen_stuerzen[1]
fx += bett('feldwind1', 2., 1, -36., 110, 3500) * huelle([(0, 3), (C0 - .15, 3), (C0, -50), (C1 - .05, -50), (C1 + .08, 2), (W1, 0), (M0 - .3, 0), (M0 + .4, -8), (BE, -4), (BE + 1, 0), (H0 - .2, 2), (H0 + .1, -50), (H1 - .1, -50), (H1 + .2, 2), (L, 3)])
fx += bett('flagge5', 1., 3, -37., 260, 5000) * huelle([(0, 2), (C0 - .15, 2), (C0, -50), (C1 - .05, -50), (C1 + .08, 0), (W1 - .1, 0), (W1 + .1, -30), (W2 - .1, -30), (W2 + .1, 0), (F0 - .1, 0), (F0 + .1, -40), (BE, -40), (BE + 1, -4), (H0 - .2, 0), (H0 + .1, -50), (H1 - .1, -50), (H1 + .2, 0), (L, 2)])
him = [(0, -60), (C0 - .12, -60), (C0 + .1, 0), (C1 - .1, 0), (C1 + .05, -60), (H0 - .15, -60), (H0 + .25, 0), (H1 - .5, 0), (H1 - .1, 4), (H1 + .12, -60), (L, -60)]; fx += bett('hoehenwind1', 8., 1, -32., 90, 4000) * huelle(him) + bett('jetinnen3', 4., 1, -33., 45, 1500) * huelle(him)
PLAN += [(0., '`feldwind1` `flagge5`', -36., 'Raumton auf dem Platz: Wind und fernes Flaggentuch'), (H0, '`hoehenwind1` `jetinnen3`', -32., 'Raumton über den Wolken: Fahrtwind und Triebwerk')]
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): offener Platz, kurz und 20 dB leiser
R = np.random.default_rng(7); n = int(.9 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .14)[:, None]; h[:int(.028 * SR)] = 0; h = band(h, 200, 4500); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-20 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik: fertige, in sich nahtlose Schleife ab t = 0 (../nato/musik2.md) ====
MUSIK = {'a': dict(titel='This Is Not It', takte=29), 'b': dict(titel='Flammable Compound', takte=27), 'c': dict(titel='Cache', takte=29)}; VORGABE = 'b'; MU = MUSIK.get(MU_NAME) or sys.exit(f'unbekanntes Stück {MU_NAME}, möglich: a, b, c')
MT = MU['takte']; tk = lambda i: round(i * L / MT * SR); mus = stueck(f'{NA}/sfx/schleife2_{MU_NAME}.48k.wav').astype(float); assert len(mus) == N, 'Musikschleife hat die falsche Länge'; print(f"Musik {MU_NAME.upper()} „{MU['titel']}“: {MT} Takte, {240 * MT / L:.1f} BPM im Film")
ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]          # weicht der Stimme sanft um bis zu 5 dB
h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = (mus - .6 * rund(lambda q: lp(q, 120), mus)) * duck; mus = mus * v_hi / np.sqrt(np.mean(hoch(mus) ** 2)) * 10 ** (MUSIK_DB / 20)          # Tiefe unter 120 Hz 8 dB leiser

# ==== Mischung auf dem Ring ====
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause zurück; Tiefe und Glanz weichen weniger, im Einstieg am wenigsten
SP = (500, 4000); fx = rund(lambda q: lp(q, 12000), fx); fx = np.tanh(fx / .70) * .70; u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO = sb(u), sb(m), sb(o); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = SATZ['frage'][1] + .02
SOLL = np.where(WA < EIN, *ABSTAND); SOLL[[w[0] == 'austritt' for w in WORTE]] -= 1; SOLL[[w[0] in ('rund', 'eintausendsiebenhundert') for w in WORTE]] -= 1.5; GLEICH = [i for i, w in enumerate(WORTE) if w[0] in ('Drinbleiben', 'rausgehen')]; GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .02, .05); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, EIN, EIN + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]
def kurve(GW, grob=300):
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang (damit Motoren und Triebwerke nicht pumpen), in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VORL[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VORL[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < grob and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 6, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
for _ in range(16):
    g = kurve(GW); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; ku, km, ko_ = q(.55 - .25 * an[:, 0]), q(1.), q(.70 - .40 * an[:, 0]); z = SU * ku + SM * km + SO * ko_; zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0); GW[GLEICH] = GW[GLEICH].min()          # beide Antworten weichen genau gleich weit aus
fxn = u * ku + m * km + o * ko_; del u, m, o, z, zq, ku, km, ko_, SU, SM, SO
# Die Musik macht nur dort Platz, wo sie im Sprachband einem Wort zu nahe kommt
SPM = (200, 4000); sbm = lambda x: rund(lambda q: band(q, *SPM), x); vqm = glatt(np.concatenate([sbm(vo)] * 2)[:, 0] ** 2, .03); VQM = np.array([vqm[i].mean() for i in IX]); mm = rund(lambda q: band(q, 280, 5000), mus); MS = [(f(mm), f(mus - mm), v, z) for f, v, z in ((sbm, VQM, SCHUTZ[0]), (sb, VQ, SCHUTZ[1]))]; GM = np.zeros(len(WA))
for _ in range(14):
    gm = kurve(GM, 450); km = np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (gm / 20))[:, None]; fehlt = np.full(len(WA), -99.)
    for a, b, v, z in MS: zq = ((a * km + b) ** 2).mean(1); fehlt = np.maximum(fehlt, z - 10 * np.log10(v / np.array([zq[i].mean() + 1e-15 for i in IX])))
    GM = np.clip(GM - np.where(fehlt > -.3, fehlt + .3, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -14, 0)
mus = mus - mm + mm * km; print('Musik weicht im Sprachband aus: im Mittel', round(float(gm.mean()), 1), 'dB, höchstens', round(float(gm.min()), 1), 'dB'); del mm, MS, a, b, km, zq
ZIEL = {'music': f'{D}/mix_nato_fahnen2_music' + (f'_{MU_NAME}' if MU_NAME != VORGABE else '') + '.flac', 'nomusic': f'{D}/mix_nato_fahnen2_nomusic.flac'}; G = 8.; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn))[:2 if MU_NAME == VORGABE else 1]:
    tmp = f'{TMP}/nato_fahnen2_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = ZIEL[kind]
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(8):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rund(lambda q: rms(band(q, *SP), .05)[:, None], x)[::480, 0]; a = sp(vo); ref = np.percentile(a, 90); breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF
    fertig = {k: stueck(v) for k, v in ZIEL.items() if os.path.exists(v)}; print('Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N, '=', round(L, 4), 's')
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(43 * SR), int(45 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz) und Abstand je Satz (200–8000 Hz, solange Tom spricht)
    fq = (sb(fxn) ** 2).mean(1); mq = (sb(mus) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; WM = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / (fq[i] + mq[i]).mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; alle = np.concatenate(IX); spr = alle[vq[alle] > laut * .01]
    pegel = lambda x: 10 * np.log10(vq[spr].mean() / x[spr].mean()); print(f'Abstand im Sprachband, während Tom spricht: Geräusche {pegel(fq):.1f} dB, Musik {pegel(mq):.1f} dB unter der Stimme')
    b2 = lambda x: rund(lambda q: band(q, 200, 8000), x); vb, fb, mb = ((b2(x) ** 2).mean(1) for x in (vo, fxn, mus)); print('je Satz (200–8000 Hz): Stimme über Geräuschen im Mittel | Geräusche im ganzen Satz gegen die Musik | lautestes 50-ms-Stück der Geräusche gegen das laute Zehntel der Stimme | knappstes Wort im Sprachband'); SA = {}
    for n, (a0, a1) in sorted(SATZ.items(), key=lambda q: q[1][0]): i = np.arange(int(a0 * SR), int(a1 * SR)) % N; j = i[vq[i] > laut * .01]; w = min((q for q in WL if a0 - .01 <= q[2] < a1), key=lambda q: q[1]); SA[n] = 10 * np.log10(vb[j].mean() / (fb[j].mean() + 1e-15)); print(f'  {KL(a0):>6}–{KL(a1):<6} {n:11s} {SA[n]:5.1f} dB | {10 * np.log10(fb[i].mean() / mb[i].mean()):+5.1f} dB | {dB(breit[int(a0 * 100):int(a1 * 100)].max()):6.1f} dB | {w[0]}: {w[1]:.1f} dB')
    print(f'Einstieg {SA["frage"]:.1f} dB, danach knappster Satz {min(v for k, v in SA.items() if k != "frage"):.1f} dB; Dafür {SA["dafuer"]:.1f} dB, Dagegen {SA["dagegen"]:.1f} dB')
    PA = lambda a0, a1: f'{dB(np.sqrt(fb[int(a0 * SR):int(a1 * SR)].mean()) / VREF):.1f} dB'; print('gleichwertig? Geräusche 200–8000 Hz im Mittel: Dafür', PA(T.jet_aus_der_wolke - .1, T.schnitt_dagegen - .1), '| Dagegen', PA(T.jets_aus_der_wolke - .1, T.formation_zieht_vorbei[0] - .1), '|| Drinbleiben', PA(*T.neigt_sich_links), '| Rausgehen', PA(*T.neigt_sich_rechts)); print('Pausen, lautestes 50-ms-Stück der Geräusche:', ' '.join(f'{KL(x)}–{KL(y)}: {dB(breit[int(x * 100):int(y * 100)].max()):.0f}' for x, y in ((2.98, 3.79), (6.7, 7.3), (9.6, 10.33), (14.13, 15.07), (16.78, 17.65), (22., 22.6), (26.7, 27.53), (28.9, 29.37), (30.92, 31.26), (34.7, 35.28), (39.75, 40.26), (42.84, 43.45), (45.4, 45.88), (49.33, 50.05), (53.04, 53.62), (56.5, 57.37), (60.02, 61.1))))
    print('je Wort im Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:10]), '| unter 12 dB nach dem Einstieg:', sum(d < 12 and t >= EIN for _, d, t in WL), 'von', len(WL), '| stärkstes Ausweichen', round(float(g.min()), 1), 'dB')
    WQ = sorted((10 * np.log10(v / mq[i].mean()), w[0], w[1]) for w, v, i in zip(WORTE, VQ, IX)); print('Musik allein 500–4000 Hz unter jedem Wort, knappste:', ', '.join(f'{w} {KL(t)} {d:.1f}' for d, w, t in WQ[:6])); print('Musik und Geräusche zusammen, knappste Wörter nach dem Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WM if q[2] >= EIN), key=lambda q: q[1])[:8]))
    mqm = (sbm(mus) ** 2).mean(1); WU = sorted((10 * np.log10(v / mqm[i].mean()), w[0], w[1]) for w, v, i in zip(WORTE, VQM, IX)); print(f'Musik 200–4000 Hz unter der Stimme: während Tom spricht {10 * np.log10(vqm[spr].mean() / mqm[spr].mean()):.1f} dB, Wörter unter 10 dB: {sum(d < 10 for d, _, _ in WU)} von {len(WU)}, knappste:', ', '.join(f'{w} {KL(t)} {d:.1f}' for d, w, t in WU[:6]))
    # 3. Verlauf
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je Takt:', ' '.join(f'{20 * np.log10(np.sqrt(np.mean(hoch(mus)[tk(i):tk(i + 1)] ** 2)) / v_hi):.0f}' for i in range(MT)))
    print('Geräusche je halbe Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{j / 2:g}:{dB(breit[j * 50:(j + 1) * 50].max()):.0f}' for j in range(int(L * 2)))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', ZIEL['music'], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; mo = {round(float(t)): float(m_) for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r) if abs(float(t) - round(float(t))) < .03}; print('fertige Datei:', ' '.join(r[r.rindex('Summary:'):].split())); print('Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{k}:{v:.0f}' for k, v in mo.items()))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P_ = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P_(x[-24000:])}  |  erste 0,5 s: {P_(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/nato_fahnen2_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32)); json.dump([(z[0], z[3], z[2]) for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/nato_fahnen2_plan.json', 'w', encoding='utf-8'))
