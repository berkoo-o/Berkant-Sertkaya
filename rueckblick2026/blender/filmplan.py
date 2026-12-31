# Zeitplan des ganzen Rückblicks (Sekunden, Take 2). Film, Ton, Textebene und Montage lesen alle von hier.
FPS = 50
DUR = 85.10            # 39 Takte „Displaced“ (110 BPM) = 85,09 s; danach beginnt alles von vorn (Schleife)
BILDER = 4255
# Flüge vor der Fassade: (Beginn, Ende, von Fach, nach Fach); 0 = Ansicht der ganzen Wand. In der Mitte des Flugs sieht man die Fassade.
FLUEGE = [
    (5.45, 6.55, 0, 1), (15.85, 17.00, 1, 2), (21.85, 23.00, 2, 3), (27.90, 29.05, 3, 4), (33.35, 34.50, 4, 5), (37.95, 39.10, 5, 6),
    (42.10, 43.25, 6, 7), (50.45, 51.60, 7, 8), (57.45, 58.60, 8, 9), (65.05, 66.35, 9, 10), (74.25, 75.40, 10, 11), (77.50, 78.65, 11, 12), (80.70, 82.30, 12, 0)]
# Miniaturen: Fach, Zeitpunkt t = 0 der Miniatur
M = {'m01_januar': (1, 6.05), 'm01b_berlin': (1, 12.60),       # Berlin: Lichter fallen von 13,6 bis 15,9 („für 45.000 Haushalte die Lichter aus“)
     'm02_februar': (2, 16.24), 'm02b_zapfsaeule': (2, 19.75),  # Preis läuft von 20,05 bis 21,65
     'm03_maerz': (3, 22.29), 'm04_april': (4, 28.31),          # April: Deckung mit dem NASA-Foto bei Miniaturzeit 2,60 = 30,91
     'm05_mai': (5, 33.74), 'm06_juni': (6, 38.32), 'm07_juli': (7, 42.48), 'm07b_kerzen': (7, 46.93), 'm08_august': (8, 50.79),
     'm09_september': (9, 57.92), 'm10_oktober': (10, 65.58), 'm10b_laden': (10, 72.00), 'm11_november': (11, 74.71), 'm12_dezember': (12, 77.84)}
ERSTE = {n: k for k, (n, _) in M.items() if 'b_' not in k}; ZWEITE = {n: k for k, (n, _) in M.items() if 'b_' in k}
AB = {1: 10.55, 2: 19.45, 7: 46.70, 10: 71.85}   # ab hier zeigt das Fach die zweite Szene, bis die Schlussansicht vorbereitet wird
SCHLUSS = 79.50       # ab hier (Kamera steckt im Dezember) laufen Fassade und alle anderen Fächer auf der Zeit t − DUR: Anschluss an Bild 0
# Originalaufnahmen: (Name, Blende hinein von, bis, Blende hinaus von, bis); hinaus = None: das Foto liegt danach im Fenster und die Kamera fliegt davon
FOTOS = {'jan': (8.55, 8.95, 10.55, 11.05), 'mrz': (26.30, 26.75, None, None), 'apr': (30.76, 31.21, None, None), 'aug': (54.20, 54.75, None, None), 'sep': (62.45, 62.90, None, None)}
# Überblendungen von der ersten auf die zweite Szene eines Monats (gleiche Bewegungsrichtung, Licht sinkt vorher ab)
WECHSEL = [(19.45, 19.85, 2), (46.70, 47.20, 7), (71.85, 72.25, 10)]
OKT_AN = 66.55        # „Da gehen Zehntausende …“: das dunkle Fach geht an
FRAGE = (81.09, 82.88)
DENN = 83.88          # „denn:“ die Fenster gehen aus, übrig bleibt der Zustand von Bild 0 (1, 5 und 9 brennen)
AUS = {12: 83.92, 7: 84.01, 3: 84.10, 11: 84.19, 2: 84.28, 8: 84.37, 6: 84.46, 4: 84.55, 10: 84.66}
SAETZE = [(0.0, 5.45), (6.05, 10.45), (10.64, 15.95), (16.24, 21.95), (22.29, 24.6), (24.88, 28.05), (28.31, 33.45), (33.74, 38.1), (38.32, 41.45), (42.48, 46.6), (46.93, 50.5), (50.79, 54.2), (54.48, 57.55), (57.92, 65.15), (65.58, 66.45), (66.64, 71.75), (72.0, 74.45), (74.71, 77.6), (77.84, 80.55), (81.09, 82.75), (82.92, 84.32)]

import math
def bild(t): return math.ceil(t * FPS - 1e-6)
def teile():
    """alle Renderaufträge: (Szene, erstes Bild, Endbild, Unterordner). 'wand' = Fassade, 'i_<Miniatur>' = Innenansicht, 'foto' = nur Foto, 'alt' = die ausgehende Szene während einer Überblendung"""
    T = [('wand', 0, bild(FLUEGE[0][1]), '')]; FO = dict(zip(FOTOS, (1, 3, 4, 8, 9)))
    for (a0, b0, _, nr), (a1, b1, _, _) in zip(FLUEGE, FLUEGE[1:]):
        t0, t1 = b0, a1; fo = [(k, v) for k, v in FOTOS.items() if FO[k] == nr]; w = [x for x in WECHSEL if x[2] == nr]; e, z = 'i_' + ERSTE[nr], 'i_' + ZWEITE.get(nr, '')
        if nr == 1: h0, h1, r0, r1 = FOTOS['jan']; T += [(e, bild(t0), bild(h1), ''), ('foto', bild(h1), bild(r0), ''), (z, bild(r0), bild(t1), '')]
        elif w: T += [(e, bild(t0), bild(w[0][0]), ''), (e, bild(w[0][0]), bild(w[0][1]), 'alt'), (z, bild(w[0][0]), bild(t1), '')]
        elif fo: T += [(e, bild(t0), bild(fo[0][1][1]), ''), ('foto', bild(fo[0][1][1]), bild(t1), '')]
        else: T.append((e, bild(t0), bild(t1), ''))
        T.append(('wand', bild(a1), bild(b1) if b1 < 80 else BILDER, ''))
    return T
if __name__ == '__main__':
    n = 0
    for x in teile(): print(x, x[2] - x[1]); n += (x[2] - x[1]) * (x[0] != 'foto')
    da = sorted(f for s_, a, b, z in teile() if not z for f in range(a, b)); assert da == list(range(BILDER)), 'Lücke oder Überschneidung'; print('Blender-Bilder', n, 'von', BILDER, 'Fassade', sum(b - a for s_, a, b, z in teile() if s_ == 'wand'))
