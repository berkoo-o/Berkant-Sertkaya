# Die ganze Stadt: Bausteine zusammenarbeiten lassen

Lies zuerst `BAUEN.md` (Baukasten, Regeln, Look). Hier steht nur, was für die Stadt dazukommt.

## Aufbau
- `stadt.py`: `Stadt()` stellt die sechs Gebäude an ihre Plätze (`PLATZ`, Spaltenabstand 36 m, Reihenabstand 32 m), dazu Straßen, Gehwege, Rasen, Bäume, Nachbarhäuser. `S.w('theater', (x, y, z))` rechnet Zellkoordinaten (Vorderseite y = 0, Straße y −12,5 … −6) in Stadtkoordinaten um; `S.obj['feuerwehr']` = alle Objekte dieser Zelle, sie heißen `feue:…`.
- Lage: links von vorn nach hinten Theater (0, 0), Feuerwehr mit Rettungswache (0, 32), Krankenhaus (0, 64); rechts von hinten nach vorn Schule (36, 64), Polizei (36, 32), Rathaus (36, 0). Dazwischen die Querstraße, Fahrbahn x 14,7 … 21,3 (Gehwege 13,2 … 22,8), von y −12,5 bis zum hinteren Rand. Straßen der Reihen: y = 32 k − 12,5 … 32 k − 6 (k = 0, 1, 2). Gehweg z = 0, Fahrbahn z = −0,06, Rasen z = −0,03.
- Vorn, in der Achse der Querstraße, liegt der gepflasterte Platz der Staatskasse: x 7,5 … 28,5, y −33,5 … −15, Mitte `KASSE` = (18, −25,5).
- `LOCH` = Kreuzung hinten (x 14,7 … 21,3, y 51,5 … 58): Mit `Stadt(loch=True)` ist dort ein Schacht bis z −1,75 ausgespart, die Fahrbahn darüber gehört `strasse.py`.
- `zeit.py`: der ganze Zeitplan, abhängig von den Sätzen des Sprechers. **Keine festen Sekunden schreiben, immer an `zeit.B('satz')`, `zeit.E('satz')` und die Ereignisse dort hängen**, denn die Zeiten sind noch geschätzt und verschieben sich mit der echten Stimme. `python zeit.py` druckt alles.
- Bild und Zeit: 1080 × 1920, 50 Bilder je Sekunde, nahtloser Loop: Das Bild bei t = L muss genau dem Bild bei t = 0 entsprechen (Lage und Bewegung).

## Ein Baustein
Ein Modul = eine Datei mit `class Teil:`; `__init__(s, S)` baut in Stadtkoordinaten, `pose(s, t, cam)` stellt den Zustand zur Videozeit t ein. **Jedes Bild hängt nur von t ab** (Bilder werden in beliebiger Reihenfolge und mehrfach gerechnet): nichts aufsummieren, keine Zufallszahlen in `pose`. Nur ändern, was sich wirklich ändert (spart Renderzeit). Viele gleiche Dinge als ein Netz oder Instanzen, nicht als tausende Objekte.

## Prüfen
```
cd /c/Users/sertk/function/ohnesteuern/blender; export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
"$LOCALAPPDATA/function-blender/Scripts/python.exe" probe.py <module> <gebäude|-|alle> <ordner> 540 16 "12.5@18,-25.5,4,-30,23,22,110" 2>&1 | grep -v "WARNING\|render   \|^$"
```
`-` statt der Gebäude baut nur Straßen und Boden (schnell); nur die Gebäude dazunehmen, die im Bild sind. Ein Render nach dem anderen, `probe.py` wartet selbst (timeout 600000 setzen, bei langen Reihen im Hintergrund laufen lassen). Kein anderes Blender starten, nichts von anderen beenden.

## Ganzes Video rendern (auch auf dem gemieteten Rechner)
- `run.py film anim|still|bilder|probe …` ist die Schnittstelle zu `kit/blender_pc.mjs` und `kit/mietrechner.sh` (Abschnitte in `../render.json`); `film.py` bleibt für schnelle Vorschauen. Der Aufbau dauert Minuten, deshalb rechnen alle laufenden Blender gemeinsam: zuerst jedes vierte Bild des ganzen Films, dann der Rest.
- Einstürze, Straßenbruch und Münzen liegen als Original in `pc-out/ohnesteuern` und verkleinert in `daten/` (`vorrat.py`). **Nach jeder neuen Physik-Rechnung `python vorrat.py packen`** und `daten/` mit hochladen, sonst bricht der gemietete Rechner beim Aufbau ab. `python vorrat.py pruefen` zeigt, ob alles zusammenpasst (beides mit dem Python, in dem Blender steckt). Auf dem gemieteten Rechner wird nie neu simuliert.
- `FUNCTION_NUR_DATEN=1` nimmt nur `daten/` (Probe auf dem PC), `FUNCTION_PARALLEL=1` schaltet die Sperren aus `zeig.py` ab.
