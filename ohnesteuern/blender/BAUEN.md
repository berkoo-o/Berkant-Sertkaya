# Ein Gebäude für die Miniaturstadt bauen

Ziel: Bilder in Endqualität. Jedes Gebäude ist auf den ersten Blick erkennbar, steckt voller stimmiger Details und zerbricht so, dass man Innenräume sieht. Maßstab: `g_schule.py` (Referenz für Aufbau, Dichte und Ablauf). Gesichtslose Figuren, keine echten Hoheitszeichen, keine echten Marken.

## Dateien
- `stk.py` Baukasten: `Haus` (quader, konvex, wand, geschoss, trennwand, decke, ziegelfeld, satteldach, attika, gesims, schild, buchstaben, lampe, teil, kind), `of`, `reihe`, Möbel (tisch, stuhl, regal, schreibtisch, bett, klimageraet, schornstein, deckenleuchte), `physik`, `schieber`.
- `stoffe.py` Oberflächen: putz, klinker, beton, quaderstein, kacheln, farbe, holz, platten, asphalt, ziegelton, kies, glas, licht, schriftbild, bildmat, bruchbeton, bruchziegel.
- `netzbau.py` `Netz`-Sammler: box, zyl, zug (Rohr), dreh (Drehkörper), ring, prisma, flach, add. Ein Teil = ein Netz.
- `umfeld.py` platte(…), hecke, bank_netz, rad_netz, tonne_netz, laterne_netz, fest(netz, ort, drehung), auto_netz(farbe, typ), kopie(netz, ort, drehung), figuren.mensch.
- `zeig.py` rendert: `python zeig.py g_<name> <ordner> <breite> <strahlen> <zeit> …` (0 = heil; `nah:x,y,z,weite` = Nahaufnahme).
**Nur die eigene Datei `g_<name>.py` anlegen und ändern.** Die gemeinsamen Dateien nicht ändern (andere arbeiten gleichzeitig damit); fehlt etwas oder ist dort ein Fehler, in der eigenen Datei lösen und im Bericht nennen.

## Aufruf (Git Bash)
```
cd /c/Users/sertk/function/ohnesteuern/blender; export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
"$LOCALAPPDATA/function-blender/Scripts/python.exe" zeig.py g_<name> <ordner> 540 16 0 0.8 1.8 3.0 2>&1 | grep -E "Haus|Physik|Ruhe|Kleb|AUS|Error|line |png"
```
Render und Physik teilen sich eine Grafikkarte; `zeig.py` wartet selbst, bis sie frei ist (timeout 600000 setzen). Kein anderes Blender starten. Mehrere Bilder mit `ffmpeg -v error -y -i a.png -i b.png -filter_complex hstack=2 x.jpg` nebeneinanderlegen und mit dem Read-Werkzeug ansehen. Zum Prüfen von Einzelheiten einmal 1080 Breite mit 32 Strahlen oder eine Nahaufnahme.

## Regeln aus der Schule (sonst gibt es Fehler)
- Vorderseite bei y = 0, Straße bei −y, Kamera von vorn links oben. Grundfläche höchstens rund 17 × 11 m, Bildbreite `weite` etwa 1,3 × Hausbreite.
- Materialien nur innerhalb von Funktionen anlegen (die Szene wird beim Start geleert).
- Zwei Körper dürfen sich im heilen Haus nie überschneiden: 2–5 mm Luft zwischen Möbeln, Wänden und Böden. Überschneidungen schießen Teile beim Losbrechen davon; die Meldung `AUSREISSER` nennt Gruppe und Heimatlage. Möglichst unter 5 von 1000 Teilen.
- `teil()` stößt mit seiner konvexen Hülle an: Große Rahmen, L-Formen oder Leitern in mehrere Teile zerlegen. Wer mit wem zusammenstößt, steht in `STOSS`.
- Bruchstücke müssen konvex sein. Runde Körper (Säulen, Türme) aus `bm_konvex` je Trommel oder Segment.
- 1000 bis 2200 Stücke sind gut. Mehr macht die Physik langsam.
- Vor dem Einsturz ist das Haus leer. Keine Figur in der Nähe der Trümmer (Figuren mit y > −12 verschwinden im Einsturz von selbst).
- Wirkungsvoll: erst eine Außenwand umlegen (`schieber`, `trenn`), sodass man in eingerichtete Räume schaut, dann das Haus zusammensacken lassen. Nicht jedes Gebäude soll gleich fallen; die Choreografie steht im Auftrag.
- Nichts Rotes außer kleinen roten Akzenten; Rot ist die Signalfarbe des Videos (Dachziegel in gedecktem Ziegelton sind in Ordnung).
- Schrift am Gebäude muss lesbar und fehlerfrei sein.

## Erfahrungen aus den sechs Gebäuden (24.12.2026)
- `stk.schieber()` springt 60 m in einem Bild und schießt lose Teile davon. Besser eine eigene unsichtbare Druckplatte mit Abstand zur Wand (`druecker()`, `druck_platte()`, `druck()` in den Modulen); steckt sie beim Loslassen auch nur 5 cm in der Wand, fliegen Stücke weg.
- Dachtafeln, Sparren und First zusammen lösen. Teile der Gruppe `first` stoßen nur an Decken und Boden und fallen durch die eigenen Dachtafeln.
- `satteldach()` baut jedes Fallrohr als eine 6 m lange Stange, `gewaende` fällt als ein Rahmen mit gefüllter Hülle: beides in Stücke teilen.
- `physik()` klebt Anbauteile (Gauben, Lampen) an stehende Wände, und dieser Kleber reißt nicht durch das Eigengewicht. Teile mit Startzeit, die sich bis zum Ende nicht bewegen, hängen in der Luft.
- `H.quader` zerlegt lange, schmale Streifen nur der Länge nach (Scheiben wie Brotlaib); `bruchfeld()` in `g_theater.py` löst das.
- `klinker()` nimmt Höhe und Fugenbreite nicht in den Materialnamen auf; zwei Varianten, die sich nur darin unterscheiden, bekommen dasselbe Material.
- Der Physikboden liegt bei z = 0, die Fahrbahn bei −0,06: Trümmer auf der Straße sonst um 6 cm absenken.
- `LICHT_AUS`, `LICHT_DAUER`, `LICHT_REST` im Modul steuern, wann und wie weich die Innenlampen verlöschen. Leuchtflächen (`licht`) verlöschen nicht mit.
- Geprüft sind bisher nur Standbilder. Vor dem Einsatz im Video je Gebäude einen kurzen laufenden Clip ansehen (ausgeblendete Ausreißer, rutschender Schutt).
