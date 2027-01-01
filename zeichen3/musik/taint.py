# „Taint“ (Hampus Naeselius, Epidemic Sound): düsterer Action-Trailer aus Orchester und Elektronik, 140 BPM, ohne Gesang. Läuft mit: python zeichen3/audio_zeichen3.py --musik=taint
# 33 Takte zu 1,7190 s füllen die 56,727 s genau. Nur gemessen, niemand hat es gehört. Eine Zeile je Abschnitt des Films: Takte der Aufnahme (ab 0) und ihr Pegel in dB.
import os, subprocess, numpy as np
ABSCHNITTE = [
    ([80, 81, 82, 83, 84, 85, 86], [2, 2, 2, 2, 2, 2, 2]),   #  0,00 s Panzer, Schild, Jagd durch die Brücke: voller Teil, Takt 80 ist der Einsatz nach dem Aufbau, der über die Naht läuft
    ([64, 65, 66, 67], [2, 2, 2, 2]),                        # 12,03 s Nebel und Leitpfosten: Schlag auf der Eins, danach treibender Puls ohne Schlagzeug
    ([88, 89, 90, 91, 92], [1, 1, 1, 1, 1]),                 # 18,91 s Laster überholt (19,35 s), das A, Wasserwand (24,5 s): zweiter voller Teil
    ([40, 41, 42], [3, 6, 8]),                               # 27,50 s Wald, blaue Reflektoren: schwerer Schlag, Atempause
    ([72, 73], [4, 3]),                                      # 32,66 s Bremsen, Absprung (33,56 s), Landung (34,34 s, Eins von 73 bei 34,38 s): Puls kommt zurück
    ([47], [5]),                                             # 36,10 s rotes Auto wechselt die Spur: Anlauf, der in die Baustelle hineinwächst
    ([104, 105, 106, 107, 108], [1, 1, 0, 0, 1]),            # 37,82 s Baustelle, 13 Baken; 44,69 s Hubschrauber (45,2 s): dichtester Teil der Aufnahme
    ([110, 111, 112, 113], [1, 1, 3, 4]),                    # 46,41 s Flug, Sturz zur Straße: Höhepunkt; 49,85 s Schlussschlag (112), Schlussfrage im Ausklang
    ([78, 79], [3, 3]),                                      # 53,29 s „falls dir gleich etwas Schweres entgegenkommt“: Aufbau ohne Bass, 79 läuft über die Naht ungeschnitten in 80
]

# Das Schlagzeug der Aufnahme liegt zwischen 2 und 6 kHz weit unter den Verzerrern und wäre auf dem Handy kaum zu hören. Deshalb wird die Einzelspur DRUMS desselben Stücks (samplegenau gleich lang) zugemischt: oberhalb 1,5 kHz und bei 120 bis 400 Hz.
HELL, KOERPER = 8., -6.          # dB der zugemischten Einzelspur
O = 'zeichen3/sfx/kandidaten/trailer'; W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); GANZ, TROMMEL, MIT = f'{O}/ES_Taint - Hampus Naeselius.wav', f'{O}/schlagzeug/ES_Taint STEMS DRUMS - Hampus Naeselius.wav', f'{O}/Taint_Schlagzeug_{HELL:+.0f}_{KOERPER:+.0f}.wav'
if not os.path.exists(f'{W}/{MIT}'):
    from scipy.io import wavfile
    from scipy.signal import butter, sosfiltfilt
    for f in (GANZ, TROMMEL):
        if not os.path.exists(f'{W}/{f}'): raise SystemExit(f'Musik fehlt: {f} (node kit/epidemic.mjs music be59f33e-84cf-4dc9-a856-598c7db4dd6c <ordner> FULL bzw. DRUMS)')
    lies = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/{f}', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    x, d = lies(GANZ), lies(TROMMEL); n = min(len(x), len(d)); x, d = x[:n], d[:n]; fl = lambda a, *b: sosfiltfilt(butter(2, *b, fs=48000, output='sos'), a, axis=0)
    y = .4 * (x + 10 ** (HELL / 20) * fl(d, 1500, 'high') + 10 ** (KOERPER / 20) * fl(d, (120, 400), 'band')); wavfile.write(f'{W}/{MIT}.{os.getpid()}.wav', 48000, y.astype(np.float32)); os.replace(f'{W}/{MIT}.{os.getpid()}.wav', f'{W}/{MIT}')

STUECK = dict(
    titel='Taint', kuenstler='Hampus Naeselius', id='be59f33e-84cf-4dc9-a856-598c7db4dd6c', datei=MIT,
    bpm=140., eins=.031,
    folge=[t for f, _ in ABSCHNITTE for t in f], pegel=[p for _, q in ABSCHNITTE for p in q],
    stimme_db=-16.5,         # Abstand unter der Stimme über 250 Hz, über alles gemessen; beim Sprechen sind es rund 19, in den Pausen rund 13
    ausweichen=.5,           # weicht der Stimme sanft um bis zu 6 dB
    mitten_db=-3.,           # Platz für die Stimme zwischen 700 und 3200 Hz
    tief=.6,
    verlauf=[(0., 3), (.1, 3), (.3, 0), (56.5, 0), (56.68, 3),               # erster Schlag, bevor Tom einsetzt
             (3.15, 0), (3.35, 2), (3.9, 2), (4.05, 0),                      # Pause nach dem Panzer
             (6.7, 0), (6.8, -2.5), (7.1, -2.5), (7.2, 1.5), (7.9, 1.5), (8.05, 0),          # Eins von Takt 84 fällt auf „dürfen.“, danach der zweite Panzer
             (11.15, 0), (11.35, 2), (12.4, 2), (12.6, 0),
             (19.2, 0), (19.32, 1.5), (20.8, 1.5), (21., -1.5), (21.25, -1.5), (21.4, 0),      # Laster überholt
             (24.3, 0), (24.42, -6), (24.8, -6), (24.95, 0),                 # Wasserwand liegt auf „nicht.“, die Musik macht Platz
             (26.5, 0), (26.7, 1.5), (27.4, 1.5), (27.5, 0),
             (48.55, 0), (48.7, 1.5), (49.95, 1.5), (50.1, 0)],
)
