# „Last Level Pt. 2“ (Heyson, Epidemic Sound): schwerer Electro, 115 BPM. Läuft mit: python zeichen3/audio_zeichen3.py --musik=lastlevel
# Eine Zeile je Abschnitt des Films: Takte der Aufnahme (ab 0) und ihr Pegel in dB. 27 Takte zu 2,1010 s füllen die 56,727 s genau. Nur gemessen, niemand hat es gehört.
ABSCHNITTE = [
    ([28, 29, 30, 31, 32, 33], [1, 1, 0, 0, 0, 0]),          #  0,00 s Panzer im ersten Bild, Schild, Jagd durch die Brücke: voller Teil, setzt in der Aufnahme genau hier ein
    ([52, 53], [4, 4]),                                      # 12,61 s Nebel und Leitpfosten: Bass fast weg, kaum Schläge
    ([76, 77], [-1, 1]),                                     # 16,81 s Laster holt auf (19,35 s): Anlauf mit Sechzehnteln, läuft in der Aufnahme ungeschnitten in den nächsten vollen Teil
    ([78, 79, 80, 81, 82], [0, 0, 0, 0, 0]),                 # 21,01 s das A am Laster, Wasserwand (24,5 s): zweiter voller Teil
    ([56], [2]),                                             # 31,52 s Reh hebt den Kopf: Atempause
    ([73, 74], [-4, -3]),                                    # 33,62 s Reh springt, rotes Auto fährt an (35,75 s): Trommelwirbel baut auf
    ([44, 45, 46, 47, 48, 49], [0, 0, 0, 0, 0, 0]),          # 37,82 s Baustelle, 13 Baken, Hubschrauber: dichteste Stelle des ersten vollen Teils
    ([25, 26, 27], [1, 1, 3]),                               # 50,42 s Schlussfrage: tiefe Trommeln ohne vollen Schlag, 27 läuft über die Naht ungeschnitten in 28
]
# (von, bis, dB): nach vorn, wo Tom nicht spricht und das Bild trägt; kurz zurück bei einzelnen Wörtern, auf die sonst ein Schlag fällt
HEBEN = [
    (3.10, 3.98, 2), (7.02, 8.02, 3), (11.05, 12.55, 2),     # nach dem Panzer · zweiter Panzer (7,43 s) und Fachwerk · Kamera sinkt in den Nebel
    (19.25, 21.10, 3), (21.12, 21.45, -2.5),                 # Laster überholt, Schwung bis auf die Eins bei 21,01 s · „Und“
    (24.38, 24.72, -7), (26.50, 28.05, 1),                   # „nicht.“ liegt unter der Wasserwand · nach dem Aufruf zu den Kommentaren
    (35.60, 37.20, 2), (39.08, 39.40, -3),                   # rotes Auto fährt an · „Weg:“
    (42.25, 43.68, 2.5), (48.50, 50.05, 2),                  # Schotter und Schwenk zum Dach · Sturz zurück zur Straße
    (52.18, 53.90, 3),                                       # dicht am Laster entlang, Druckluft
]
RAMPE = .08          # so schnell (s) geht es in jede Hebung hinein und wieder heraus
STUECK = dict(
    titel='Last Level Pt. 2', kuenstler='Heyson', id='c7e81fe9-d904-47e4-8433-cc55798a29ec', datei='zeichen3/sfx/kandidaten/elektro/ES_Last Level Pt. 2 - Heyson.wav',
    bpm=115., eins=0.,          # gemessen 115,005 BPM; die Schläge sitzen bei 0,000 s, nicht wie zuerst gemessen bei 0,036 s
    folge=[t for f, _ in ABSCHNITTE for t in f], pegel=[p for _, q in ABSCHNITTE for p in q],
    verlauf=[(0., 0.)] + [v for a, b, d in HEBEN for v in ((a, 0.), (a + RAMPE, d), (b - RAMPE, d), (b, 0.))],
    stimme_db=-16.,          # Mittel über alles, über 250 Hz: Durch die Hebungen sind es beim Sprechen rund 20 dB unter der Stimme, in den Pausen rund 12
    mitten_db=-4., tief=.5, ausweichen=.5,          # Platz für die Stimme bei 700 bis 3200 Hz, die Schläge (120 bis 400 Hz und 2 bis 6 kHz) treten dadurch hervor
)
