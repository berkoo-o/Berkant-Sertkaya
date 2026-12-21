# Die ungewöhnlichsten Kennzeichen: Stiltests in Blender (Stand 21.12.2026)

Die drei Stiltests sind mit Blender 5.3 (Cycles, Pfadverfolgung) gerendert, nicht mit Three.js. Blender läuft in der Cloud als Python-Modul: `python3.13 -m venv venv && venv/bin/pip install bpy numpy scipy pillow`.

- `blender/kzlib.py` gemeinsame Bausteine (Blech mit echter Prägung, Licht, Kamera), `blender/plates.py` alle Schilder.
- `blender/A.py` „Prägewerk“, `blender/B.py` „Museum“, `blender/C.py` „Domino“.
- Standbilder: `cd blender && ../venv/bin/python run.py C still 540 10 test 1.0 3.0`; Clip: `run.py C anim 810 12 vC 5 192` (Bilder, die es schon gibt, werden übersprungen). Die Clips beginnen nicht alle bei Bild 0: A 0–191, B 18–176 (Vorhang fällt genau auf „Eisbär“), C 5–191 (Auto ist im ersten Bild da).
- `silk.npy` (Stoffsimulation, 32 MB) liegt nicht im Repository und wird beim ersten Lauf von B neu gerechnet (etwa drei Minuten).
- Textebene: `node kennzeichen/ov.mjs A <ordner>/oA 192` (B 159, C 187), Ton: `python3 audio_stiltest.py`, Zusammenbau: `N0=0 bash comp.sh A vA ausgabe.mp4` (`N0` = erstes Bild: B 18, C 5).
- Schriften: OFL (Inter Tight, Poppins, Overpass, Barlow, Cairo, M PLUS 1p, Pacifico, Saira, Rubik); FE-Schrift aus der Vektorvorlage von Wikimedia Commons; HDRIs von `@pmndrs/assets` (CC0).
- Eingebaute Befunde der drei Prüf-Agenten (21.12.2026): Presse und Walze 0,2 s früher, P und 7 gleich schwarz, Kamera ohne Richtungswechsel; Vorhang 0,6 s früher, Kamera endet genau mittig, Stange wird hochgezogen, Wandbilder über dem Bären; Dominobahn flacher, die letzten zwei Steine parallel, Zettel nur hinter dem Schild mit Mindestabstand, Schärfe erst bei „das hier“ auf BLANK, Lack matter (keine Sonnenblitze).
- Prüfung vor dem Zusammenbau: `python ausreisser.py <ordner> <erstes Bild> <letztes Bild + 1>` meldet Einzelbilder, die von beiden Nachbarn abweichen. Cycles rechnet auf der CPU sehr selten ein Bild falsch (eine Fläche wird schwarz, etwa 1 von 50 bis 200 Bildern); so ein Bild einfach löschen und noch einmal rendern.
