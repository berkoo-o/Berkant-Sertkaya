# Jahresrückblick 2026: Bauanleitung (Blender 5.3 als Python-Modul, Cycles)

## Worum es geht
TikTok-Video (9:16, 85 s) „Das ist 2026 alles passiert“: eine Wand mit zwölf beleuchteten Fächern (3 Spalten × 4 Reihen), in jedem Fach eine kleine, hochwertige, bewegte Miniatur zu einem Monat. Die Kamera fliegt nacheinander hinein, und das Modell geht deckungsgleich in eine echte Aufnahme über. Der Auftraggeber verlangt höchste Qualität („dieses Video muss alles sprengen“). Maßstab ist ein teurer Kinotrailer mit echten Modellbauten, nicht ein Low-Poly-Spiel und kein Spielzeug: echte Proportionen, echte Materialien mit Gebrauchsspuren, filmisches Licht mit klarer Lichtrichtung, Tiefe mit Vorder-, Mittel- und Hintergrund. Nichts Kindisches.

## Fach und Schnittstelle (`rb.py` lesen, dort steht alles)
- Fach in eigenen Koordinaten: x −0,5 … 0,5, y 0 (offene Vorderseite) … 1,2 (Rückwand), z 0 … 1,25. Die Kamera kommt von −y, oben ist +z.
- Eine Miniatur = eine Datei `mNN_monat.py` mit `def bau() -> Mini`. Muster:
```python
from rb import *
def bau():
    m = Mini(3)
    huelle(m, verlauf_mat('m03_himmel', [(0,'#…'),(.5,'#…'),(1,'#…')], .6), M('m03_boden', '#…', .8))
    ob = m.an(link(bpy.data.objects.new('m03_x', netz.netz())), bewegt=True)
    m.lampe((.3,.1,1.1), (0,.6,.2), .3, 40., '#ffd9a8')
    warn = m.glut(leucht('m03_warn', '#ff2a1a', 8.))
    def bewegung(t): ob.location.x = .02*math.sin(t*.7); m.glut_setzen(warn, 8. if (t % 1.4) < .7 else .3)
    m.bewegung = bewegung; m.kam['nah'] = lambda t: ((0,-.30,.66), (0,.75,.54), 43.5); return m
```
- Alles hängt an `m.wurzel` (über `m.an(...)`, auch Leerobjekte). Der Stil verschiebt und dreht nur die Wurzel, in einem Stil liegt das Fach sogar auf dem Rücken. Deshalb: keine Weltkoordinaten, in Shadern nur Object-Koordinaten (nie Generated/World/Position), Netze an der Wurzel unverzerrt.
- Bewegung läuft nur über `bewegung(t)`, t = Sekunden seit Beginn des Monatssatzes. Sie muss für jedes t von −10 bis +100 stimmen, stetig sein, ohne Sprung, und unabhängig von der Reihenfolge der Aufrufe (Bilder werden durcheinander gerendert). Was sich ändert, muss angemeldet sein: Objekte mit `bewegt=True` (Ort, Drehung, Größe), Zahlenwerte über `m.vals.append((datenblock, 'pfad'))` (Materialknoten-Eingang: `(knoten.inputs[..], 'default_value')`, Shape Keys: `(key, 'value')`). `hide_render` nie zeitabhängig benutzen.
- Licht: nur `m.lampe` (AREA, POINT, SPOT; keine Sonne, keine Welt), alles Leuchtende mit `m.glut(material)` anmelden, damit `licht(k)` das Fach dimmen kann. Mit k = 0 muss das Fach schwarz sein.
- Alle Namen von Materialien, Objekten und Bildern beginnen mit `mNN_`, denn alle zwölf Miniaturen stehen in derselben Szene und `M()`/`leucht()` merken sich Materialien nach Namen.
- Bewegte Wasserfläche: `wasser(...)`. Figuren (gesichtslos, 1,77 m, Füße auf z = 0): `figuren.py` mit `mensch`, `bewegt`, `geher` (Größe über `s=`). Weitere Baukästen zum Übernehmen (Code in die eigene Datei kopieren, nicht von dort importieren): `../../krieg/blender/` (Lkw, Autos, Himmel, Jet), `../../ohnesteuern/blender/` (Häuser `stk.py`, `umfeld.py`, `verkehr.py`), `../../zeichen3/blender/heli.py`, `../../nato_fahnen2/blender/`, `../../superwahljahr/blender/`, `../../kuba3d/src/` (Three.js, Hafen Havanna als Vorbild).

## Gestaltung
- Jedes Fach muss in 0,3 Sekunden erkennbar sein, auch wenn es nur 300 Pixel breit ist: ein klares Hauptmotiv, groß (rund die halbe Fachbreite oder mehr), kräftiger Helligkeitskontrast zum Hintergrund, eine eigene Farbstimmung je Monat. Drumherum viele stimmige Einzelheiten für die Nahaufnahme, aber nichts, was dem Hauptmotiv Konkurrenz macht.
- Hauptmotiv in der Mitte der Tiefe (y 0,45 bis 0,8), im unteren und mittleren Teil (z 0,1 bis 0,8). Darüber ruhiger Himmel, denn dort steht im Video der Titel. Vor y 0,12 nichts Hohes, dort fliegt die Kamera durch.
- Immer sichtbare Bewegung (ruhig, physikalisch glaubhaft), auch schon bei t < 0, während man nur die Wand sieht.
- Kameras in `m.kam`: `'nah'` (Einstellung im Fach, langsame Fahrt von höchstens 0,06 Einheiten je Sekunde, Linse 43.5 = 45° senkrecht) muss gut komponiert sein und darf nie über den Rand des Fachs hinausschauen (`zeig.py` warnt). Das Bild ist 9:16 hochkant; Titel oben (Bildhöhe 15 bis 28 %), Untertitel unten (72 bis 82 %).
- Verboten: Logos, echte Marken, Hoheitszeichen von Armeen, Parteilogos, Figuren, die echten Personen ähneln, Gesichter, Blut, Tote, Explosionen auf Menschen, Schrift mit Fehlern, erfundene Zahlen. Keine roten Kreise oder Wellenringe. Zurückhaltend und würdig bei Krieg, Krankheit und Tod.
- Nichts darf ineinanderstecken, schweben (außer es fliegt) oder flackern (keine zwei Flächen auf gleicher Höhe, Abstand mindestens 0,002).
- Rechenzeit: höchstens 350.000 Flächen je Miniatur (Wiederholungen als verknüpfte Kopien desselben Netzes), Aufbau unter 12 s, Bilder höchstens 1024 px, keine Volumen, keine Partikel, keine Haare, Glas sparsam, höchstens 6 Lampen. Lichtkegel als Kegelnetz mit durchsichtigem, nach außen auslaufendem Leuchtstoff.

## Ansehen
```
cd /home/user/Berkant-Sertkaya/rueckblick2026/blender; export PYTHONDONTWRITEBYTECODE=1
/tmp/claude-0/s/292135342584/scratchpad/kz/venv/bin/python zeig.py m03_maerz fach 330 16 /tmp/claude-0/s/292135342584/scratchpad/rb/t_m03 0 2>&1 | grep -E "Platz|Aufbau|Bild|!!|Error|line "
```
- `fach` = Blick von vorn aufs ganze Fach, `nah` (oder ein anderer Name aus `m.kam`) = Kamera im Fach, `fach:0` = Licht aus. Mehrere Zeiten in einem Aufruf sind viel schneller als mehrere Aufrufe.
- Der Rechner hat nur 4 Kerne. `zeig.py` und die Stil-Skripte warten selbst auf einen von zwei Rechenplätzen (`platz()`); diesen Weg nie umgehen, nichts anderes Schweres starten, kein Hintergrundlauf ohne Ende. Testbilder klein halten (Breite 270 bis 360, 12 bis 20 Strahlen); erst am Schluss je ein Bild mit 540 px und 32 Strahlen.
- Bilder mit dem Read-Werkzeug wirklich ansehen und ehrlich beurteilen: Würde das in einem Kinotrailer bestehen? Mindestens vier Runden verbessern. Zuerst Komposition und Licht, dann Einzelheiten.
- Nur die eigene(n) Datei(en) anlegen oder ändern. Gemeinsame Dateien nicht ändern, Fehler dort im Bericht nennen. Nichts committen, nichts pushen, keine Prozesse anderer beenden, nichts löschen außer eigenen Testbildern.
