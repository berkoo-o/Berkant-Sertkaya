# Silvesternacht in Zahlen (Stand 01.01.2027)

Zahlen und Quellen: `ideen/Silvester_2026_27_Zahlen.md`. **Gewählt am 01.01.2027: Stil 4 „Der Morgen danach“** („Nimm das mit den Böllern“). Das ganze Video: `Drehbuch_Silvester_Bilanz.md`, Szene `blender/film.py` (Zeiten `plan.py`, Gegenstände `teile.py`), Text `ov.html`, Ton `ton.py`, Texte `social/Texte.md`. Rendern über `render.json`.

Vorschau in der Cloud: `cd silvester_bilanz/blender`, `OHNE_UNSCHAERFE=1 BOUNCES=3 SCHNELL=1 FPS=50 python run.py film anim 324 6 <ordner> 0 2618 2` (4 s je Bild mit zwei Kernen). Einzelbilder: `run.py film still 1080 40 <ordner> <sekunden…>`. Der Ordner `blender/` ist für `film.py` vollständig, die übernommenen Module stammen aus `krieg/blender/` und `boeller/blender/`.

Vier Stiltests liegen in `stiltests/`, die Szenen dazu in `blender/N1.py` bis `N4.py`.

| Nr. | Stil | Datei | Daten im Bild |
|---|---|---|---|
| 1 | Deutschland aus dem All | `N1.py` | rote Säulen: Berlin 28, NRW 24, Hannover 13, Hamburg 6, Leipzig 6 = 77 |
| 2 | 77 Helme auf nasser Straße | `N2.py` | 7 × 11 Helme: 71 Polizei, 5 Feuerwehr (gelb), 1 Rettungsdienst (weiß) |
| 3 | Röntgenbild | `N3.py`, Bild aus `xr.py` | Kinderhand mit Böller, gerechnet (kein echtes Röntgenbild) |
| 4 | Der Morgen danach | `N4.py` | Balken aus gestapelten Böllern, 77 Stück, ein Böller je verletzter Einsatzkraft |

NRW zählt 23 Polizisten und einen Feuerwehrmann aus dem Kreis Wesel.

Rendern: alle Dateien aus `krieg/blender/` und `boeller/blender/` mit diesen hier in einen Arbeitsordner legen (für die Funken `run.py` mit `netz`, siehe unten), `python xr.py` einmal starten, dann `python run.py N1 still 1080 40 f1 1`. Text: `python text.py`.

`run.py` aus `krieg/blender/` ruft `pose.netz` nicht auf, dann fehlen Feuerwerk und Lichtscheine. Deshalb liegt hier eine eigene `run.py`.
