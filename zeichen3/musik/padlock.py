# „Padlock“ (Taelimb, Epidemic Sound): Drum and Bass, 175 BPM, die schnelle Verfolgungsjagd. Läuft mit: python zeichen3/audio_zeichen3.py --musik=padlock
# Eine Zeile je Abschnitt des Films: Takte der Aufnahme (ab 0) und ihr Pegel in dB. 41 Takte zu 1,3836 s füllen die 56,727 s genau. Nur gemessen, niemand hat es gehört.
ABSCHNITTE = [
    ([48, 49, 50, 51, 52, 53, 54, 55], [0, 0, 0, 1, 1, 1, 1, 1]),   #  0,00 s Panzer im ersten Bild, Schild, Jagd durch die Brücke: voller Teil, setzt in der Aufnahme genau hier ein
    ([112, 113, 114, 115], [0, 2, 3, 4]),                   # 11,07 s Sturzflug in den Nebel, Leitpfosten: Bass weg, Ruheteil
    ([142, 143], [0, 0]),                                    # 16,60 s Überholer ist vorbei, zwei Punkte: Anlauf auf den Laster
    ([80, 81, 82, 83, 84, 85, 86], [0] * 7),                 # 19,37 s Laster überholt (19,35 s), das A, Wasserwand (24,5 s): voller Teil
    ([124, 125, 126, 127], [1] * 4),                         # 29,06 s Reflektor, Reh hebt den Kopf und springt: Atempause, die langsam dichter wird
    ([46, 47], [-2] * 2),                                    # 34,59 s rotes Auto fährt an: Anlauf, leiser als der Einsatz danach
    ([96, 97, 98, 99], [2, 2, 2, 1]),                        # 37,36 s Baustelle, 13 Baken: voller Teil, Einsatz genau auf „An der Baustelle“
    ([104, 105, 106, 107, 108], [0, 0, 1, 1, 0]),            # 42,89 s Schotter, Hubschrauber, Abwind (45,66 s): nächster voller Teil statt 100 bis 104, weil in 102 und 103 der Bass aussetzt
    ([43, 44, 45, 46, 47], [-2, -2, -1, 0, 0]),              # 49,81 s Schlussfrage: Anlauf mit weniger Schlag, 47 läuft über die Naht ungeschnitten in 48
]
# Sprechpausen und Action: Hier tritt die Musik zusätzlich nach vorn (von, bis, dB); beim nächsten Wort ist sie wieder zurück.
VORN = [
    (3.25, 4.02, 6), (7.20, 8.00, 6),                        # Panzer ist vorbei; zweiter Panzer und Einfahrt in die Brücke
    (11.2, 12.6, 2), (14.3, 14.8, 4),                        # Nebel
    (19.30, 21.0, 6), (23.12, 23.45, 3), (24.86, 25.3, 5), (26.6, 28.1, 6),   # Laster überholt, nach dem A, nach der Wasserwand, freie Fahrt
    (31.3, 32.25, 5), (35.75, 37.2, 4),                    # rotes Auto kommt und fährt an
    (39.5, 39.72, 3), (42.36, 43.65, 6.5),                 # Tiefflug an den Baken, Schotter
    (46.8, 47.05, 4), (48.63, 50.02, 6.5),                   # Hubschrauber dreht ab, Sturz zur Straße
    (52.35, 53.95, 6),                                       # nach der Schlussfrage
]
STUECK = dict(
    titel='Padlock', kuenstler='Taelimb', id='0f2b5a94-e729-4df4-aefb-3aff8333cf20', datei='zeichen3/sfx/kandidaten/elektro/ES_Padlock - Taelimb.wav',
    bpm=175., eins=-.002,
    folge=[t for f, _ in ABSCHNITTE for t in f], pegel=[p for _, q in ABSCHNITTE for p in q],
    verlauf=[(24.25, 0), (24.4, -8), (24.72, -8), (24.8, 0),   # „nicht.“ liegt schon unter der Wasserwand, dort macht die Musik Platz
             (56.42, 0), (56.54, 4), (0, 3), (.1, 0)]         # der Anlauf schiebt über die Naht in das erste Bild
            + [p for a, b, d in VORN for p in ((a - .06, 0), (a + .12, d), (b - .2, d), (b + .04, 0))],
    stimme_db=-14.2,         # über den ganzen Umlauf gerechnet; solange Tom spricht, sind es gemessen 18 dB unter der Stimme, in den Pausen 9
    mitten_db=-4.5, tief=.5, ausweichen=.45,
)
