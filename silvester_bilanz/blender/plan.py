"""Zeitplan der Silvester-Bilanz. Alle Zeiten in Sekunden des fertigen Videos; die Stimme (Take 1) bekommt drei kleine zusätzliche Pausen, damit die Schleife genau 24 Takte bei 110 BPM lang ist."""
FPS = 50; BILDER = 2618; DUR = BILDER / FPS                      # 52,36 s
PAUSEN = [(28.18, .45), (33.04, .40), (42.17, .25)]              # (Stelle in der Aufnahme, zusätzliche Sekunden)
def tt(t): return t + sum(p for s, p in PAUSEN if t > s)          # Aufnahme → Video
P = 49.76                                                        # Länge einer Straßenperiode = 8 Häuser: Nach P Metern sieht die Straße wieder genauso aus
ORTE = [('Leipzig', 6), ('Hamburg', 6), ('Hannover', 13), ('NRW', 24), ('Berlin', 28)]
TAKT, VOR = .155, -.34
def landung(k, i): return VOR + TAKT * (i + 1) + .031 * ((k * 3) % 5)            # Böller i in Säule k schlägt auf
KARTE = {'Berlin': 7.45, 'NRW': 8.95, 'Hannover': 10.85, 'Hamburg': 12.95, 'Leipzig': 13.60}
BLAU, GELB, WEISS = 14.55, 16.55, 18.25                          # Polizei, Feuerwehr, Rettungsdienst
WAGEN = (19.9, 38., 14.)                                         # Löschfahrzeug: Zeit, Ort y, Tempo in m/s
RING0, ZEIGER = 22.55, (23.42, 24.95)                            # 60 Böller fallen als Uhr, die Rakete läuft auf 25
CUFF = (25.35, 1.75)                                             # 409 Handschellen: Beginn, Dauer der Welle
VGL = 43.55; VGL_TAKT = .088                                     # Vergleich mit dem Vorjahr
