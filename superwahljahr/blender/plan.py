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
HBC, HBF, SLC, SLF = (-.6614, 1.2560), 3.0, (-1.44, -1.14), 1.7 # Bremen und Saarland sind vergrößert (Mitte, Faktor)
# Alles je Land: (x, y, z der Standfläche). Maße: Wappen auf Messingstange .24 breit, Oberkante .44 über dem Boden; Kalender .22 breit, .21 hoch; Säulen je .10 breit, .011 je Prozent
WAPPEN = {'SH': (-.17, 2.05, .264), 'NW': (-1.02, .33, .264), 'SL': (-1.61, -1.03, .264), 'NI': (-.42, .94, .264), 'HB': (-.62, 1.31, .384)}
KALENDER = {'SH': (-.27, 1.75, .264), 'NW': (-1.02, -.05, .264), 'SL': (-.93, -1.22, .050), 'NI': (-.33, .58, .264), 'HB': (-1.04, 1.14, .264)}
SAEULEN = {'SH': (.07, 1.97, .264), 'NW': (-.74, .22, .264), 'SL': (-1.28, -1.04, .264), 'NI': (-.10, .82, .264), 'HB': (-.24, 1.22, .264)}          # Mitte der Säulengruppe
WZ = {'leuchtturm': (-.46, 1.96, 'SH'), 'holstentor': (.10, 1.67, 'SH'), 'dom': (-1.32, .10, 'NW'), 'foerderturm': (-1.62, -1.27, 'SL'), 'muehle': (-.62, .74, 'NI'), 'musikanten': (-.80, 1.24, 'HB'), 'kutter': (-1.25, 1.95, None)}      # Wahrzeichen: x, y, Land
WZG = {'leuchtturm': .85, 'holstentor': .80, 'dom': .95, 'foerderturm': .70, 'muehle': .92, 'musikanten': .80, 'kutter': .8}
NADEL = {'SH': (-.02, 1.60, .264), 'NW': (-.56, .42, .264), 'SL': (-1.30, -.90, .264), 'NI': (.22, .58, .264), 'HB': (-.47, 1.33, .384)}            # Stecknadeln des roten Fadens (Reihenfolge = REIHE)
KS, SB, SA = .011, .100, .125                                   # Höhe je Prozent, Breite einer Säule, Abstand der Säulenmitten
RATM = (1.12, .62, .050); RATG = .58                            # Bundesrat steht in Berlin/Brandenburg: Mitte der geraden Kante, Maßstab gegenüber dem Baustein (Radius dort 1,05 → .61)
