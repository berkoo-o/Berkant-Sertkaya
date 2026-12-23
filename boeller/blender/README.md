# Böllerverbot – Blender-Szenen

Hier liegen die drei Stiltests (Stand 23.12.2026). Jedes Modul baut seine Szene mit `build(breite, hoehe, spp)` und stellt mit `pose(t)` jedes Bild unabhängig von der Reihenfolge ein.

| Modul | Stil | Was man sieht |
|---|---|---|
| `SA2.py` | 1 „Grenzstraße“ | Blick aus den eigenen Augen: Die Hand mit dem Böller macht einen Schritt über die Grenze, der Anhänger klappt von „ERLAUBT“ auf „ab 400 € STRAFE“ um, das Feuerwerk endet an einer Lichtwand |
| `SB2.py` (nutzt `SB.py`) | 2 „Schneekugel am Neujahrsmorgen“ | Eine Figur trägt einen Riesenböller über die Grenze, dann fährt die Kamera durchs Glas zurück, und die Nacht ist eine Schneekugel im hellen Zimmer |
| `SC2.py` (nutzt `SC.py`) | 3 „Aus dem All“ | Der Riesenböller hüpft über die leuchtende Grenze, die Niederlande färben sich rot |

Gemeinsame Teile: `bo_teile.py` (Böller mit Anhänger), `feuerwerk.py` (Funken aus echten Flugbahnen), `sa_teile.py` (Straße, Häuser, Fahnen), `hand_teile.py`, `lauf_teile.py` (Figur trägt den Böller), `nacht_karte.py` und `geo.py` (Nachtkarte).

Die Grundmodule `kzlib.py`, `krlib.py`, `sylib.py`, `g_teile.py`, `bahn_teile.py`, `figuren.py`, `figuren.npz`, `run.py` und die Schriften sind unverändert und liegen in `krieg/blender/`. Zum Rendern beide Ordner in einen Arbeitsordner kopieren, zum Beispiel:

```bash
mkdir -p arbeit && cp krieg/blender/* arbeit/ && cp boeller/blender/* arbeit/ && cd arbeit && FPS=25 python run.py SC2 anim 1080 7 bilder 0 165
```

Kartendaten: Grenzen und Küsten aus Natural Earth (gemeinfrei), Stadtlichter nach Lage und Einwohnerzahl aus GeoNames (CC BY 4.0, über das Paket all-the-cities).

Textebene: `boeller/ov_stiltest.html?s=1|2|3` mit `node boeller/ov_stiltest.mjs <stil> <ordner> <bilder> 25`. Ton: `python boeller/audio_stiltest.py`.
