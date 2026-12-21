# Die ungewöhnlichsten Kennzeichen: Stiltests in Blender (Stand 21.12.2026)

Die drei Stiltests sind mit Blender 5.3 (Cycles, Pfadverfolgung) gerendert, nicht mit Three.js. Blender läuft in der Cloud als Python-Modul: `python3.13 -m venv venv && venv/bin/pip install bpy numpy scipy pillow`.

- `blender/kzlib.py` gemeinsame Bausteine (Blech mit echter Prägung, Licht, Kamera), `blender/plates.py` alle Schilder.
- `blender/A.py` „Prägewerk“, `blender/B.py` „Museum“, `blender/C.py` „Domino“.
- Standbilder: `cd blender && ../venv/bin/python run.py C still 540 10 test 1.0 3.0`; Clip: `run.py C anim 864 12 hC 0 192` (Bilder, die es schon gibt, werden übersprungen).
- `silk.npy` (Stoffsimulation, 32 MB) liegt nicht im Repository und wird beim ersten Lauf von B neu gerechnet (etwa drei Minuten).
- Textebene: `node kennzeichen/ov.mjs A <ordner>/oA 192`, Ton: `python3 audio_stiltest.py`, Zusammenbau: `bash comp.sh A hA ausgabe.mp4`.
- Schriften: OFL (Inter Tight, Poppins, Overpass, Barlow, Cairo, M PLUS 1p, Pacifico, Saira, Rubik); FE-Schrift aus der Vektorvorlage von Wikimedia Commons; HDRIs von `@pmndrs/assets` (CC0).
