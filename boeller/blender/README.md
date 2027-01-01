# Böllerverbot – Blender-Szenen

Hier liegen die drei Stiltests (Stand 23.12.2026). Jedes Modul baut seine Szene mit `build(breite, hoehe, spp)` und stellt mit `pose(t)` jedes Bild unabhängig von der Reihenfolge ein.

| Modul | Stil | Was man sieht |
|---|---|---|
| `SA2.py` | 1 „Grenzstraße“ | Blick aus den eigenen Augen: Die Hand mit dem Böller macht einen Schritt über die Grenze, der Anhänger klappt von „ERLAUBT“ auf „ab 400 € STRAFE“ um, das Feuerwerk endet an einer Lichtwand |
| `SB2.py` (nutzt `SB.py`) | 2 „Schneekugel am Neujahrsmorgen“ | Eine Figur trägt einen Riesenböller über die Grenze, dann fährt die Kamera durchs Glas zurück, und die Nacht ist eine Schneekugel im hellen Zimmer |
| `SC2.py` (nutzt `SC.py`) | 3 „Aus dem All“ | Der Riesenböller hüpft über die leuchtende Grenze, die Niederlande färben sich rot |

## So geht es nach dem Einstieg weiter

**Stand 23.12.2026: Das Video ist auf Wunsch des Nutzers pausiert.** Alle zehn Stationen sind gebaut und lassen sich laden, die zweite Prüfung durch einen anderen Agenten wurde aber mitten in der Arbeit angehalten und fehlt noch. Die drei Stiltests sind noch nicht in voller Auflösung gerendert.

Die zehn Stationen aus dem Drehbuch sind eigene Bausätze (`st_*.py`, Grundlage `st_basis.py`): echte Größe in Metern, Unterkante auf z = 0, Vorderseite nach −Y, alles hängt an `s.wurzel`. `Station(ort, dreh, gross)` stellt sie in jeden Stil, `setze(**werte)` stellt das Bild ein, `probe(t)` ist der Ablauf mit den Zeiten aus dem Drehbuch. Einzeln ansehen auf der Prüfbühne: `STATION=st_laden:LadenDE LICHT=nacht|schnee|all python run.py st_test still 300 12 <ordner> 2.6 3.4`.

| Modul | Zeigt, wie der Stil weitergeht |
|---|---|
| `SA3.py` | Die Station ersetzt ein Haus an derselben Straße, der Blick dreht sich dorthin, der Böller bleibt in der Hand (`STATION=…`, `SEITE=-1` links oder `1` rechts) |
| `SB3.py` | Die Station steht allein in der Schneekugel, das Messingschild nennt das Land (`STATION=…`, `SCHILD=ÖSTERREICH`), das Schneegestöber verdeckt den Umbau |
| `SC3.py` | Die Station steht übergroß auf der Nachtkarte in ihrem Land, der Böller landet daneben (bisher fest: Ortsschild in Österreich; südlich von 46° endet die Karte) |

Die Grenze ist in Stil 1 und 2 eine durchgehende leuchtende Linie. Weiße Kreuze sähen nach Baarle an der belgischen Grenze aus.

Gemeinsame Teile: `bo_teile.py` (Böller mit Anhänger), `feuerwerk.py` (Funken aus echten Flugbahnen), `sa_teile.py` (Straße, Häuser, Fahnen), `hand_teile.py`, `lauf_teile.py` (Figur trägt den Böller), `nacht_karte.py` und `geo.py` (Nachtkarte).

Die Grundmodule `kzlib.py`, `krlib.py`, `sylib.py`, `g_teile.py`, `bahn_teile.py`, `figuren.py`, `figuren.npz`, `run.py` und die Schriften sind unverändert und liegen in `krieg/blender/`. Zum Rendern beide Ordner in einen Arbeitsordner kopieren, zum Beispiel:

```bash
mkdir -p arbeit && cp krieg/blender/* arbeit/ && cp boeller/blender/* arbeit/ && cd arbeit && FPS=25 python run.py SC2 anim 1080 7 bilder 0 165
```

Kartendaten: Grenzen und Küsten aus Natural Earth (gemeinfrei), Stadtlichter nach Lage und Einwohnerzahl aus GeoNames (CC BY 4.0, über das Paket all-the-cities). Wird es Stil 3, muss „Stadtlichter: GeoNames“ in die Quellenzeile oder in die Beschreibung.

Textebene des ganzen Videos: `boeller/ov.html?s=1|2|3` mit `node boeller/ov.mjs <stil> <ordner> 3491 50`, Ton `python boeller/audio_boeller.py <stil>`. Textebene der Stiltests: `boeller/ov_stiltest.html?s=1|2|3` mit `node boeller/ov_stiltest.mjs <stil> <ordner> <bilder> 25`. Ton: `python boeller/audio_stiltest.py`.
