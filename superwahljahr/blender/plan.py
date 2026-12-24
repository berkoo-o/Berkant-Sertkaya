# „Superwahljahr 2027: Wohnst du in einem dieser fünf Länder?“ – gemeinsamer Plan: Zeiten (Sekunden im Video = Stimme), Orte und Farben. Alle Module lesen nur hier.
# WUNSCH DES NUTZERS (24.12., 01:47): „Meinst du nicht das ist zu viel Details?“ → ruhig und klar statt kleinteilig: wenige, große, saubere Formen; keine Häuser, kaum Bäume, keine Kleinteile ohne Aussage. Das gilt für alle Teile.
# Netze, die sich je Bild ändern (Faden, Blätter): setze(t) wird beim Rendern nach frame_set noch einmal für jedes Bild aufgerufen (run.py, pose.netz), Lagen von Objekten in mov werden vorher gebacken.
# Karte: 1 Einheit = Karteneinheit, x = Osten, y = Norden, z = oben; die Kamera steht im Süden, alles Aufgestellte blickt nach −y.
FPS = 50; N = 3927; L = N / FPS                                 # 78,54 s = 36 Takte bei 110 BPM (78,545 s), nahtlose Schleife: Bild N ist wieder Bild 0
FARBE = {'SH': '#2f78bd', 'NI': '#f0b51f', 'NW': '#1fa07a', 'SL': '#7a55c4', 'HB': '#ea6a1f'}      # Landesfarben wie im alten Video, etwas kräftiger
CREME = '#efe8da'; ROT = '#e01e2b'                              # Karte; roter Faden
PARTEI = {'CDU': '#24242a', 'SPD': '#d3202f', 'Grüne': '#4fa23f', 'AfD': '#2ea6df'}
NAME = {'SH': 'Schleswig-Holstein', 'NW': 'Nordrhein-Westfalen', 'SL': 'Saarland', 'NI': 'Niedersachsen', 'HB': 'Bremen'}
REIHE = ('SH', 'NW', 'SL', 'NI', 'HB')                          # Platz 5 … Platz 1
TERMIN = {'SH': (18, 'April'), 'NW': (25, 'April'), 'SL': (18, 'April'), 'NI': (26, 'September'), 'HB': (30, 'Mai')}                     # 2027, alles Sonntage
UMFRAGE = {'SH': (('CDU', 33), ('Grüne', 19)), 'NW': (('CDU', 30), ('AfD', 18)), 'SL': (('SPD', 33), ('AfD', 21)), 'NI': (('SPD', 27), ('CDU', 21), ('AfD', 21)), 'HB': (('SPD', 20), ('CDU', 21))}
QUELLE = {'SH': 'Infratest dimap, 3.12.2026', 'NW': 'Infratest dimap, 15.11.2026', 'SL': 'Infratest dimap, 4.11.2026', 'NI': 'Infratest dimap, 19.11.2026', 'HB': 'INSA, 19.8.2026'}
STIMMEN = {'SH': 4, 'HB': 3, 'NI': 6, 'NW': 6, 'SL': 3}         # im Bundesrat, zusammen 22 von 69
# ---- Zeiten
STOSS = {'NW': .16, 'NI': .50, 'SH': .82, 'SL': 1.12, 'HB': 1.46}   # Einstieg: so schießen die fünf Blöcke aus der Karte (Moment des Anschlags oben)
SINK = {'HB': 76.85, 'SL': 77.10, 'SH': 77.32, 'NI': 77.54, 'NW': 77.76}   # Schluss: die Blöcke fahren wieder bündig in die Karte (Beginn, je .55 s), damit der Einstieg nahtlos folgt
WEIT = 2.7                                                      # die Kamera ist oben, alle fünf Länder sind zu sehen („Dann wählst du 2027 neu“)
HINTEN = 7.45; ACHTZIG = 8.95                                   # „… liegt inzwischen die Partei hinten, die dort seit über achtzig Jahren regiert“
RANG = 10.9; RANGLISTE = 12.35                                  # „Hier ist das Superwahljahr als Rangliste, von deutlich bis hauchdünn“
AN = {'SH': 15.38, 'NW': 23.46, 'SL': 31.70, 'NI': 41.46, 'HB': 49.02}                              # „Platz fünf“ … „Und Platz eins?“
LAND = {'SH': 16.38, 'NW': 24.42, 'SL': 32.90, 'NI': 42.55, 'HB': 50.58}                            # Name des Landes fällt
DATUM = {'SH': 17.78, 'NW': 25.78, 'SL': 34.34, 'NI': 43.62, 'HB': 52.66}                           # Datum fällt: das Kalenderblatt steht
WERT = {'SH': (19.15, 21.78), 'NW': (27.40, 29.22), 'SL': (35.55, 37.70), 'NI': (45.40, 47.30), 'HB': (57.26, 59.30)}   # Säulen wachsen ab … / der Abstand wird genannt
WEG = {'SH': 23.30, 'NW': 31.50, 'SL': 41.30, 'NI': 48.80, 'HB': 60.60}                             # die Kamera verlässt das Land: Kalender und Säulen verschwinden
ALLEIN = 39.06                                                  # „Aber allein regieren könnte sie nicht mehr“: eine graue Fragezeichen-Säule rückt an die SPD-Säule heran
SEIT = (53.94, 57.2)                                            # „Hier regiert die SPD seit 1945“: Zähler 1945 … 2026
WOANDERS = 60.73; TROTZDEM = 62.90; RAT = 63.82; DRITTEL = 65.06; STOPP0 = 67.90; PRAEMIE = 70.26; STOPP = 71.42     # Bundesrat; Geld kommt ab STOPP0; Stempel „gestoppt“ schlägt bei STOPP auf
FRAGE = 72.34; SCHREIB = 75.50; NOCH = 77.38                    # „Welche Regierung wird 2027 abgewählt?“ / „Schreib das Land …“ / „Und verrat mir noch:“
CTA = (36.6, 40.4)                                              # Blase „Folgen“
# ---- Höhen und Orte
ZF = .050; HUBH = {'SH': .21, 'NI': .21, 'NW': .21, 'SL': .21, 'HB': .33}
OBEN = {k: ZF + .004 + h for k, h in HUBH.items()}              # Oberkante der ausgefahrenen Blöcke (.264, Bremen .384); auf dem Block liegen nochmal bis .006 Gelände
HBC, HBF, SLC, SLF = (-.669, 1.2867), 4.6, (-1.46, -1.18), 2.0  # Bremen und Saarland sind vergrößert (Mitte, Faktor); Mitte so gewählt, dass die vergrößerte Fläche frei liegt
# ---- Stationen: überall derselbe Aufbau um einen Punkt S (Rat der Prüfer vom 24.12.): links das Wappen, rechts erst der Kalender, dann an derselben Stelle die Säulen; alles steht auf dem Block, gleiche Standlinie
STATION = {'SH': (-.30, 1.92), 'NW': (-1.22, .30), 'SL': (-1.36, -1.19), 'NI': (-.10, .80), 'HB': (-.59, 1.13)}
BO = .0012                                                      # Gelände über der Oberkante des Blocks (in den freien Kreisen eben)
DW, DR = -.205, .0875                                           # Mitte des Wappens und der rechten Seite gegenüber S
WAPPEN = {k: (x + DW, y, OBEN[k] + BO) for k, (x, y) in STATION.items()}
KALENDER = {k: (x + DR, y, OBEN[k] + BO) for k, (x, y) in STATION.items()}
SAEULEN = {k: (x + DR + (.0075 if k == 'NI' else 0), y, OBEN[k] + BO) for k, (x, y) in STATION.items()}
WZ = {'leuchtturm': (.0, 2.062, 'SH'), 'dom': (-.938, .372, 'NW')}      # Wahrzeichen: x, y, Land; rechts neben den Säulen, sonst nirgends
WZG = {'leuchtturm': .66, 'dom': .38}
KS, SB, SA, SB3, SA3 = .0125, .115, .135, .092, .105            # Höhe je Prozent; Breite und Abstand bei zwei und bei drei Säulen
VORSCHAU = (-.30, -.50, ZF + BO)                                # zwei neutrale Säulen „?“ auf dem hellen Land (6,2 bis 10,9 s)
WTAB = {k: [(STOSS[k] + .45, 5.02 + .05 * i), (RANG + .35 + .08 * i, WEG['SH'] - .10 if k == 'SH' else AN['SH'] - .45)] + ([(LAND[k] - .22, WEG[k] - .10)] if k != 'SH' else []) + [(FRAGE + .75 + .10 * i, SINK[k] - .50)] for i, k in enumerate(REIHE)}      # Fenster, in denen das Wappen steht
KTAB = {k: (DATUM[k] - 1.0, min(WERT[k][0], SEIT[0] if k == 'HB' else 99) - .44) for k in REIHE}        # Fenster des Kalenders
ZTAB = (SEIT[0] - .24, 56.78)                                   # Zählwerk in Bremen
RATM = (1.12, .62, .050); RATG = .58                            # Bundesrat steht in Berlin/Brandenburg: Mitte der geraden Kante, Maßstab gegenüber dem Baustein (Radius dort 1,05 → .61)
