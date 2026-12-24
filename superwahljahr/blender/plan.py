# „Superwahljahr 2027: Welcher Chefsessel wackelt?“ – gemeinsamer Plan: Zeiten (Sekunden im Video, = Stimme), Orte und Maße. Alle Module lesen nur hier.
# Karte: 1 Einheit = Karteneinheit, x = Osten, y = Norden, z = oben; die Kamera steht im Süden, alles Aufgestellte blickt nach −y.
import math
FPS = 50; L = 32 * 4 * 60 / 110; N = 3491                      # 69,818 s = 32 Takte bei 110 BPM, nahtlose Schleife: Bild N ist wieder Bild 0
FARBE = {'SH': '#3f7fb6', 'NI': '#e2b23a', 'NW': '#2f9b7c', 'SL': '#7a62b5', 'HB': '#d9742c'}      # Landesfarben wie im alten Video
PARTEI = {'CDU': '#26262c', 'SPD': '#c8202f', 'Grüne': '#4f9a45', 'AfD': '#2ea3dc'}
NAME = {'SH': 'Schleswig-Holstein', 'NW': 'Nordrhein-Westfalen', 'SL': 'Saarland', 'NI': 'Niedersachsen', 'HB': 'Bremen'}
REIHE = ('SH', 'NW', 'SL', 'NI', 'HB')                          # Platz 5 … Platz 1
TERMIN = {'SH': '18. April', 'NW': '25. April', 'SL': '18. April', 'NI': '26. September', 'HB': '30. Mai'}
UMFRAGE = {'SH': (('CDU', 33), ('Grüne', 19)), 'NW': (('CDU', 30), ('AfD', 18)), 'SL': (('SPD', 33), ('AfD', 21)), 'NI': (('SPD', 27), ('CDU', 21)), 'HB': (('SPD', 20), ('CDU', 21))}
QUELLE = {'SH': 'Infratest dimap, 3.12.2026', 'NW': 'Infratest dimap, 15.11.2026', 'SL': 'Infratest dimap, 4.11.2026', 'NI': 'Infratest dimap, 19.11.2026', 'HB': 'INSA, 19.8.2026'}
STIMMEN = {'SH': 4, 'HB': 3, 'NI': 6, 'NW': 6, 'SL': 3}        # im Bundesrat, zusammen 22 von 69
# ---- Zeiten
STOSS = (.90, 1.42, 1.80, 2.05)                                 # der kippende Bremer Sessel schlägt auf (nach dem Bruch)
ZUG = .60                                                       # ein Sägezug hin und zurück; die Phase passt über die Naht
KRACH = .62                                                     # das angesägte Bein bricht (Säge zieht von 0 bis hierhin die letzten zwei Züge)
WEIT = 3.2                                                      # die Kamera ist oben, alle fünf Sessel sind zu sehen; „Superwahljahr 2027“
RANG = 8.12                                                     # „Hier ist die Rangliste“
AN = {'SH': 12.02, 'NW': 20.04, 'SL': 28.24, 'NI': 38.08, 'HB': 45.62}                              # „Platz fünf“ … „Und Platz eins?“
LAND = {'SH': 13.0, 'NW': 21.0, 'SL': 29.3, 'NI': 39.2, 'HB': 47.1}                                 # Name des Landes fällt
WERT = {'SH': (15.88, 18.42), 'NW': (24.08, 25.70), 'SL': (32.18, 34.22), 'NI': (42.10, 43.90), 'HB': (52.3, 54.26)}   # Säulen wachsen ab … / der Abstand wird genannt
ALLEIN = 35.50; PARTNER = 36.30                                 # „Aber allein regieren …“: ein zweiter, grauer Sessel rückt neben den roten
SEIT = (49.14, 52.1)                                            # „Hier regiert die SPD seit über achtzig Jahren“
SAEGE = 52.3                                                    # ab „In der letzten Umfrage“ sägt es am Bremer Sessel, bis zum Bruch am Anfang der Schleife
GELD = 55.75; RAT = 57.34; DRITTEL = 58.55; STOPP0 = 60.9; PRAEMIE = 62.96; STOPP = 64.72; FRAGE = 65.70; SCHREIB = 67.42; DENN = 69.28
CTA = (33.2, 36.9)                                              # Blase „Folgen“
# ---- Orte (Mitte der Sesselfüße) und Höhen der Oberkanten
SITZE = {'SH': (-.330, 1.930), 'NI': (-.255, .700), 'NW': (-1.080, .285), 'SL': (-1.460, -1.115), 'HB': (-.640, 1.262)}
ZF, ZT, ZB, ZTISCH = .050, .150, .270, -.115                    # flache Länder, Wahlländer, Bremen, Tisch neben dem Brett
SG = .30                                                        # Maßstab der Sessel: 1 m = 0,30 Einheiten (Sessel rund 0,24 breit und 0,38 hoch)
BRETT = (-2.12, 2.12, -2.80, 2.72)                              # x0, x1, y0, y1 des Kartenbretts
SAEULEN = {'SH': (.020, 1.985), 'NW': (-.735, .330), 'SL': (-1.905, -1.050), 'NI': (.070, .760), 'HB': (-1.150, 1.215)}          # Mitte der zwei Säulen, je 0,115 breit, 0,013 Einheiten je Prozent
WZ = {'leuchtturm': (-.605, 2.055, 'SH'), 'holstentor': (.062, 1.705, 'SH'), 'dom': (-1.345, -.045, 'NW'), 'foerderturm': (-1.182, -1.215, 'SL'), 'muehle': (-.468, .885, 'NI'), 'musikanten': (-.842, 1.388, 'HB'), 'kutter': (-1.35, 2.05, None)}   # Wahrzeichen: x, y, Land
SLC, SLF = (-1.600, -1.130), 1.6                                # Saarland ist wie Bremen vergrößert, damit der Sessel darauf Platz hat
WZG = {'musikanten': .85, 'foerderturm': .80, 'holstentor': .92, 'leuchtturm': .85, 'dom': 1., 'muehle': .78, 'kutter': 1.}          # Größe der Wahrzeichen
PARTNERORT = (-.830, -1.150); PR = .158; PH = .012                         # Platz des zweiten Sessels neben dem Saarland; Radius der Sockelscheibe unter jedem Sessel
KS = .013; SB = .115
RATM = (-.35, 3.35)                                             # Mitte der geraden Kante des Bundesrat-Halbkreises (nördlich des Bretts auf dem Tisch), Radius 1,05, offen nach Süden
RATR = 1.05
