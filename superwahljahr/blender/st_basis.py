"""Grundlage der Stationen im Böller-Video. Jede Station ist ein Bausatz in echter Größe (Meter): Unterkante auf z = 0, Mitte bei x = 0, Vorderseite nach −Y zur Kamera.
Alles hängt an s.wurzel, deshalb lässt sich jede Station in jedem Stil aufstellen (Straße in echter Größe, klein in der Schneekugel, riesig auf der Nachtkarte).
Kein Zustand, kein Zufall ohne festen Startwert: setze(**werte) stellt jedes Bild allein aus den Werten ein."""
from sa_teile import *
from figuren import *

class Station:
    masse = (1., 1., 1.)                  # Breite, Tiefe, Höhe in m (Platzbedarf in Ruhe und Bewegung)
    ziel = None                           # Blickpunkt der Kamera in m, sonst Mitte der Station
    abstand = None                        # Kameraabstand in m, sonst passend zu Breite und Höhe
    WERTE = {}                            # Stellgrößen mit Ruhewert, z. B. {'zu': 0.}; jede einzeln stetig, meist 0 … 1
    def __init__(s, ort=(0, 0, 0), dreh=0., gross=1., licht=1.):
        s.wurzel = empty(type(s).__name__.lower(), ort); s.wurzel.rotation_euler = (0, 0, dreh); s.wurzel.scale = (gross,) * 3
        s.gross, s.licht, s.mov, s.vals = gross, licht, [], []; s.bau(); s.setze()
    def an(s, *O):
        """hängt Objekte an die Station (Ort, Drehung und Maßstab bleiben in Stationsmetern) und gibt sie zurück"""
        for o in O: o.parent = o.parent or s.wurzel
        return O[0] if len(O) == 1 else O
    def lampe(s, art, ort, ziel, watt, farbe=(1, 1, 1), groesse=.2, kegel=1.6, weich=.6):
        """Lampe, deren Leistung zum Maßstab passt: watt gilt für echte Größe; art 'AREA', 'SPOT' oder 'POINT'. Rückgabe (Objekt, Lichtdaten)"""
        l = bpy.data.lights.new('lampe', art); l.energy = watt * s.licht * s.gross ** 2; l.color = farbe
        if art == 'AREA': l.shape = 'RECTANGLE'; l.size = l.size_y = groesse
        else: l.shadow_soft_size = groesse
        if art == 'SPOT': l.spot_size, l.spot_blend = kegel, weich
        o = link(bpy.data.objects.new('lampe', l)); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); s.an(o); return o, l
    def bau(s): raise NotImplementedError
    def stell(s, **w): pass               # setzt Lagen und Materialwerte aus den Stellgrößen
    def setze(s, **w): s.w = {**s.WERTE, **w}; s.stell(**s.w)
    def probe(s, t): return {}            # Beispielablauf in Sekunden (Zeiten aus dem Drehbuch, die Station beginnt bei 0)
    dauer = 4.                            # Länge des Beispielablaufs
