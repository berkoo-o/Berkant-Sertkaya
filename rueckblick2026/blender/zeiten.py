# Zeitplan der Stiltests (Sekunden). Ton: Sprecher Take 2, Satz 1 ab 0,00, April-Satz ab 5,85.
ENDE_WAND = 5.60      # bis hier Blick auf die Wand
FLUG = (5.60, 6.75)   # Flug ins April-Fach, die Öffnung wird bei etwa 6,35 durchflogen
APRIL0 = 5.85         # Beginn des April-Satzes: laden(4).pose(t - APRIL0)
MATCH = 8.45          # hier steht die Kamera genau auf mini.kam['match'], das Modell deckt sich mit dem NASA-Foto
BLENDE = (8.30, 8.75) # 2D-Überblendung ins Foto (macht die Nachbearbeitung), die Kamera gleitet dabei unmerklich weiter
RENDER_ENDE = 8.80    # so weit rendert Blender; danach nur noch das Foto bis 11,15
OKT_AUS = 4.45        # „vergessen“: Fach 10 (Oktober) flackert und geht aus
WORTE = [(0.13, 'Das ist 2026 alles passiert,'), (3.16, 'und mindestens einen Monat'), (4.59, 'hast du schon vergessen.'), (5.85, 'Im April fliegen vier Menschen'), (7.45, 'um den Mond,'), (8.33, 'weiter weg von der Erde'), (9.49, 'als je ein Mensch zuvor.')]

# ---------- Fachlicht im Einstieg: die Fächer schalten sich nacheinander ein (je ein hörbares „Klack“) ----------
AN = {1: -9., 5: -9., 9: -9., 6: .10, 2: .20, 7: .30, 11: .40, 3: .50, 8: .60, 12: .72, 4: .84, 10: 1.00}   # 1, 5, 9 brennen schon in Bild 0
def hell(nr, t):
    """Helligkeit 0 … 1 von Fach nr zur Zeit t: springt an, flackert einmal kurz nach; Oktober (10) flackert ab OKT_AUS und erlischt"""
    d = t - AN[nr]
    if d < 0: return 0.
    k = 1. if d > .22 else (.75 if d < .05 else .35 if d < .10 else .9)
    if nr == 10 and t > OKT_AUS:
        u = t - OKT_AUS; k = .25 if u < .06 else .9 if u < .16 else .12 if u < .24 else .7 if u < .34 else max(0., .30 * (1 - (u - .34) / .25))
    return k
# ---------- Lage des NASA-Fotos „The Edge of Two Worlds“ (3840 × 2560) im Bild 1080 × 1920 ----------
def foto(t):
    """(x0, Maßstab, oben): Fotopunkt (px, py) liegt im Bild bei ((px − x0) · Maßstab, py · Maßstab + oben). Darüber ist Schwarz."""
    return 800. + 159. * (t - MATCH), .6, 384.
MOND = (-2673.6, 4046.2, 4745.7); ERDE = (2577.2, 1293.2, 350.8)   # Mitte x, y und Radius im Foto (eingepasst, Abweichung unter 5 px)
