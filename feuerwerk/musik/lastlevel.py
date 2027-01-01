# „Last Level Pt. 2“ (Heyson, Epidemic Sound): schwerer Electro, 115 BPM, dieselbe Musik wie in zeichen3/. Läuft mit: python feuerwerk/audio_feuerwerk.py --musik=lastlevel
# Eine Zeile je Abschnitt des Films: Takte der Aufnahme (ab 0) und ihr Pegel in dB. 28 Takte zu 2,1039 s füllen die 58,909 s genau (0,8 % langsamer als die Aufnahme). Nur gemessen, niemand hat es gehört.
# Die ganze Aufnahme steht auf dem Grundton D. Die Takte 44, 90 und 94 lassen den Bass auf der Eins weg und schlagen auf der Zwei voll ein. Im Film liegt die Zwei genau auf dem ersten Batterieschuss (15,25 s) und dem Knall im Karton (44,71 s), beim Vulkan (51,02 s) ein Sechzehntel davor.
ABSCHNITTE = [
    ([28, 29], [1, 1]),                                      #  0,00 s Raketen im Kasten: voller Teil auf dem ersten Bild, setzt in der Aufnahme genau hier ein
    ([98, 99, 100, 101, 102], [0, 0, 0, 0, 5]),              #  4,21 s Raketenstart (4,42 s; der Bass holt Luft und schlägt bei 4,73 s ein), Zerlegung (7,74 s), Sturz zum Platz: hellster Teil; 101 und 102 klingen beim Lesen der Nummer von selbst aus
    ([44, 45], [0, 0]),                                      # 14,73 s Bass weg, bis bei „Null“ der erste Schuss kracht
    ([48, 49, 50, 51, 52], [0, 0, 0, 0, 4]),                 # 18,94 s Prüfnummern, Fächer (20,54 s), „Finger davon“: voller Teil; 51 verliert den Bass, 52 fällt bei „bedeutet N-E-M“ (27,35 s) ungeschnitten in die Atempause
    ([59], [4]),                                             # 29,45 s „Das verrate ich dir nicht“: nur Puls, am Ende schwillt ein Becken in den Aufschlag des Kreisels (31,63 s)
    ([72, 73, 74], [-2, -1, -1]),                            # 31,56 s P1, Knallerkette, Prüflampen: Aufbau mit Trommelwirbel, ohne Bass
    ([101, 102], [0, 5]),                                    # 37,87 s Airbag (38,05 s): voller Schlag, klingt ungeschnitten in den ruhigen Karton aus (39,97 s)
    ([59], [3]),                                             # 42,08 s „Die Explosionsgefahr ist gering“: Puls und Becken, das auf den Karton zuläuft
    ([94, 95], [0, 0]),                                      # 44,18 s Bass weg, bis es bei „hoch“ im Karton knallt; Landung und Rückflug (47,2 s) im vollen Teil
    ([74], [-2]),                                            # 48,39 s Zündschnur: Trommelwirbel ohne Bass
    ([90, 91], [0, 0]),                                      # 50,49 s „mindestens“ fast leer, dann Schlag und Ausbruch (51,15 s): Höhepunkt mit Fontäne und Skyline
    ([26, 27], [2, 3]),                                      # 54,70 s Schlussfrage und Rückweg: tiefe Trommeln ohne vollen Schlag, 27 läuft über die Naht ungeschnitten in 28
]
# (von, bis, dB): nach vorn, wo Tom nicht spricht und das Bild trägt
HEBEN = [
    (1.84, 2.20, 2), (4.60, 5.18, .5), (7.25, 7.75, 3),      # erste Rakete zerlegt sich · Flug durch die Gasse · Anlauf auf die große Zerlegung
    (10.79, 11.57, 1.5), (16.60, 16.96, 2),                  # Landung vor der Batterie · nach dem vierten Schuss
    (18.77, 19.33, 2), (21.84, 22.13, 2),                  # Fahrt zu Batterie 2 · nach dem Fächer
    (26.14, 27.03, 3.5), (28.45, 29.39, 2.5),                # Kreisel zischt los · nach der Frage zum NEM
    (31.87, 32.66, 1.5), (38.58, 39.58, 1.5),                # Schwung zum Lenkrad · Airbag füllt das Bild
    (43.63, 43.97, -1), (47.61, 48.40, 1),                   # Becken nicht zu laut · Rückflug in die Gasse
    (50.12, 50.42, 2), (52.26, 53.43, 3.5), (55.59, 56.48, 1),          # Wirbel auf dem Höchststand · Fontäne und Schau am Turm · nach der Schlussfrage
]
NAHT = [(58.41, 0), (58.49, 2), (58.90, 2), (0., 2), (.06, 2), (.14, 0)]          # letzter Anlauf und der erste Schlag im ersten Bild
# (von, bis, dB): nur im Sprachband (500 bis 4000 Hz) kurz zurück bei Wörtern, die sonst mehr als 1,5 dB gegen die alte Mischung verlören; Bass und Becken laufen durch
FREI = [
    (4.10, 4.26, -1.5), (9.22, 9.38, -1.5), (9.82, 9.94, -1), (9.98, 10.10, -2.5), (10.46, 10.79, -3),          # F · und · musst · du · lösen.
    (12.16, 13.05, -4), (13.44, 13.64, -1.5), (14.64, 14.91, -2.5),    # Ziffern hier verraten, · das · hat:
    (18.08, 18.77, -2.5), (19.64, 20.16, -1.5), (20.20, 20.48, -7.5),  # B-A-M. · Prüfnummern · aus der
    (22.36, 22.48, -7), (22.48, 23.40, -1), (23.48, 23.64, -4), (23.84, 24.79, -.5),             # die · Registriernummer · oder · C-E-Zeichen,
    (25.44, 25.72, -1), (25.74, 26.14, -4), (27.02, 27.14, -7.5), (27.14, 27.34, -2.5), (27.38, 27.89, -5),     # Finger · davon. · Und · was · bedeutet
    (32.89, 33.49, -2.5), (33.85, 33.97, -4.5), (34.01, 34.21, -2.5),  # P eins · du · nicht
    (36.09, 36.21, -2), (37.85, 37.97, -6), (39.84, 40.04, -2.5), (43.04, 43.16, -3.5),          # für · für · Punkt · ist
    (46.40, 46.52, -2.5), (46.52, 46.64, -5.5),                        # auf · das
    (48.49, 48.69, -2.5), (49.21, 49.41, -1.5), (57.05, 57.25, -1.5),  # beim · gilt · wie
]
RAMPE, KURZ = .08, .05          # so schnell (s) geht es in jede Hebung und jede Absenkung hinein und wieder heraus
STUECK = dict(
    titel='Last Level Pt. 2', kuenstler='Heyson', id='c7e81fe9-d904-47e4-8433-cc55798a29ec', datei='zeichen3/sfx/kandidaten/elektro/ES_Last Level Pt. 2 - Heyson.wav',
    bpm=115., eins=0.,          # gemessen 115,005 BPM, die Schläge sitzen bei 0,000 s
    folge=[t for f, _ in ABSCHNITTE for t in f], pegel=[p for _, q in ABSCHNITTE for p in q],
    weich={7: .003, 21: .012},          # aus dem Ruhigen in den Bruch: kurz überblendet, sonst blitzt der volle Takt davor auf
    verlauf=NAHT + [v for a, b, d in HEBEN for v in ((a, 0.), (a + RAMPE, d), (b - RAMPE, d), (b, 0.))],
    mitten_verlauf=[(i / 100, min(0., *(d * max(0., min(1., (i / 100 - a) / KURZ + 1, (b - i / 100) / KURZ + 1)) for a, b, d in FREI))) for i in range(5891)],
    stimme_db=-17.2,         # Mittel über alles, über 250 Hz: beim Sprechen gemessen 19,3 dB unter der Stimme, in den Pausen 13
    mitten_db=-5., tief=.4, ausweichen=.5,          # Platz für die Stimme bei 700 bis 3200 Hz, die Schläge (120 bis 400 Hz und 2 bis 6 kHz) treten dadurch hervor
)
